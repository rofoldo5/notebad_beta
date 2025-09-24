from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import Note
from schemas import NoteCreate, NoteResponse
#import requests
import os
from dotenv import load_dotenv

load_dotenv()
GLOCKE_API_KEY = os.getenv("GLOCKE_API_KEY")
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
# crear nota
@app.post("/notes/", response_model=NoteResponse)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    db_note = Note(content=note.content)
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note

#obtener todas las notas

@app.get("/notes/", response_model=list[NoteResponse])
def read_notes(db: Session = Depends(get_db)):
    return db.query(Note).all()

#obtener nota por id

@app.get("/notes/{note_id}", response_model=NoteResponse)
def read_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
    return note

#exportar nota a text .txt

@app.get("/notes/export/{note_id}")
def export_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
    return {"filename": f"note_{note_id}.txt", "content": note.content}

#resumir nota con IA GROK

@app.post("/notes/summarize/{note_id}")
def summarize_note(note_id: int, title: str, content: str, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
#eliminar nota
@app.delete("/notes/{note_id}")
async def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
    db.delete(note)
    db.commit()
    return {"mensaje": "Nota eliminada"}

@app.put("/notes/{note_id}")
async def update_note(note_id: int, content: str, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
    note.content = content
    db.commit()
    db.refresh(note)
    return {"id": note.id, "content": note.content}

    #llamada a la api GROK

    headers = {"Authorization": f"Bearer {GROK_API_KEY}"}
    payload = {"prompt": f"Resume el siguiente texto en 2-3 frases: {note.content}"}
    response = requests.post("https://api.x.ai/grok/v1/completions", json=payload, headers=headers)

    if response.status_code == 200:
        summary = response.json().get("response", "Error al resumir la nota")
        return {"summary": summary}
    else:
        raise HTTPException(status_code=500, detail="Error al conectar con la API de GROK")
    
