from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from models.slide import Slide
from utils.auth import get_current_user
from database.db import get_db
from services.qa_service import answer

router = APIRouter(prefix="/api",tags=["Study questions"])

class Query(BaseModel):
    slide_id: int
    question: str = Field(min_length=2,max_length=800)

@router.post("/ask")
def ask(q: Query, user=Depends(get_current_user), db=Depends(get_db)):
    doc = db.query(Slide).filter_by(id=q.slide_id,user_id=user.id).first()
    if not doc: raise HTTPException(404,"Document not found")
    try:
        return answer(q.question,doc.chunks)
    except Exception:
        raise HTTPException(502,"Could not generate an answer. Check the model configuration.")
