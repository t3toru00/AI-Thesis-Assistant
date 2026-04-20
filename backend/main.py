import os
import json
from typing import Dict, List, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title='AI Thesis Assistant API')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

UPLOAD_DIR = 'uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

# In-memory store for demo purposes
conversations: Dict[str, List[Dict[str, str]]] = {}
uploaded_docs: Dict[str, Dict[str, str]] = {}

class ChatRequest(BaseModel):
    session_id: str
    message: str
    mode: str = 'explain'
    use_uploaded_doc: bool = True

class ChatResponse(BaseModel):
    reply: str
    history: List[Dict[str, str]]

class ResetRequest(BaseModel):
    session_id: str

SYSTEM_PROMPTS = {
    'explain': (
        'You are an academic thesis assistant. Give clear, accurate, structured explanations '
        'for a student working on a thesis. Use plain language first, then add technical depth if helpful.'
    ),
    'rewrite': (
        'You are an academic writing assistant. Rewrite user text in a formal, concise, '
        'academic tone while preserving meaning. Do not invent sources or claims.'
    ),
    'quiz': (
        'You are a study coach. Generate short quiz questions with model answers based on the user input '
        'or uploaded document context. Keep the output easy to study from.'
    ),
    'summarize': (
        'You are a summarization assistant for thesis work. Produce concise but useful summaries, '
        'highlighting key claims, methods, limitations, and useful follow-up questions.'
    )
}


def call_gemini(system_prompt: str, history: List[Dict[str, str]], user_message: str) -> str:
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise HTTPException(status_code=500, detail='Missing GEMINI_API_KEY in backend/.env')

    try:
        import google.generativeai as genai
    except ImportError as exc:
        raise HTTPException(status_code=500, detail='google-generativeai package is not installed') from exc

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')

    history_text = '\n'.join(
        f"{item['role'].upper()}: {item['content']}" for item in history[-8:]
    )

    prompt = f"""
System instructions:
{system_prompt}

Conversation so far:
{history_text if history_text else 'No prior conversation.'}

User message:
{user_message}
""".strip()

    response = model.generate_content(prompt)
    return response.text.strip() if response.text else 'No response generated.'


@app.get('/')
def root():
    return {'message': 'AI Thesis Assistant backend is running'}


@app.post('/chat', response_model=ChatResponse)
def chat(req: ChatRequest):
    session_history = conversations.setdefault(req.session_id, [])
    system_prompt = SYSTEM_PROMPTS.get(req.mode, SYSTEM_PROMPTS['explain'])

    doc_context = ''
    if req.use_uploaded_doc and req.session_id in uploaded_docs:
        content = uploaded_docs[req.session_id]['content']
        doc_context = f"\n\nUploaded document context:\n{content[:12000]}"

    user_payload = req.message + doc_context
    reply = call_gemini(system_prompt, session_history, user_payload)

    session_history.append({'role': 'user', 'content': req.message})
    session_history.append({'role': 'assistant', 'content': reply})

    return ChatResponse(reply=reply, history=session_history)


@app.post('/upload')
async def upload_file(session_id: str, file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename or '')[-1].lower()
    raw = await file.read()
    content = ''

    if ext in {'.txt', '.md'}:
        content = raw.decode('utf-8', errors='ignore')
    elif ext == '.pdf':
        try:
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(raw))
            pages = []
            for page in reader.pages[:20]:
                pages.append(page.extract_text() or '')
            content = '\n'.join(pages)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f'Could not read PDF: {exc}') from exc
    else:
        raise HTTPException(status_code=400, detail='Only .txt, .md, and .pdf files are supported in this starter project.')

    if not content.strip():
        raise HTTPException(status_code=400, detail='No readable text found in uploaded file.')

    filepath = os.path.join(UPLOAD_DIR, file.filename)
    with open(filepath, 'wb') as f:
        f.write(raw)

    uploaded_docs[session_id] = {
        'filename': file.filename,
        'content': content.strip()
    }

    return {
        'message': 'File uploaded successfully',
        'filename': file.filename,
        'preview': content[:500]
    }


@app.post('/reset')
def reset_chat(req: ResetRequest):
    conversations[req.session_id] = []
    return {'message': 'Conversation reset'}


@app.get('/session/{session_id}')
def get_session(session_id: str):
    return {
        'history': conversations.get(session_id, []),
        'document': uploaded_docs.get(session_id)
    }
