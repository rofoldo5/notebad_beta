from pydantic import BaseModel
from datetime import datetime

class NoteCreate(BaseModel):
    content: str

class NoteResponse(BaseModel):
    id: int
    content: str
    created_at: datetime

    class Config:
        orm_mode = True