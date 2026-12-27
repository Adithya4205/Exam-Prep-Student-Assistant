"""Offline integration test. Isolates the database, documents and account."""
import os, tempfile, io, secrets
from pathlib import Path
from fastapi.testclient import TestClient
from docx import Document

def run():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(DATABASE_URL="sqlite:///"+tmp+"/study.db",UPLOAD_DIR=tmp+"/uploads",
            JWT_SECRET_KEY=secrets.token_hex(32),GROQ_API_KEY="")
        from app import app
        with TestClient(app) as c:
            def call(path,method="post",**kwargs):
                r=c.request(method,path,**kwargs)
                if r.status_code>=300: raise AssertionError((path,r.status_code,r.text[:280]))
                print(r.status_code,path)
                return r.json()
            assert call("/health","get")["status"]=="healthy"
            pwd=secrets.token_urlsafe(15)
            email="learner@example.org"
            call("/api/auth/register",json=dict(email=email,username="learner",password=pwd))
            login=call("/api/auth/login",json=dict(email=email,password=pwd))
            c.headers["Authorization"]="Bearer "+login["access_token"]
            call("/api/auth/me","get")
            text=Document()
            text.add_paragraph("Linear regression predicts a continuous outcome based on one or more features. Classification assigns observations to discrete classes. Validation measures performance on examples held out from training. Generalisation describes how well a model handles previously unseen examples.")
            file=io.BytesIO();text.save(file)
            doc=call("/api/slides/upload",files={"file":("Learning.docx",file.getvalue(),"application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
            n=doc["id"];assert doc["num_chunks"]>0
            call("/api/slides/","get")
            answer=call("/api/ask",json=dict(slide_id=n,question="What does linear regression predict?"))
            assert "continuous" in answer["answer"],answer
            assert call("/api/ask",json=dict(slide_id=n,question="astronomy"))["answer"].startswith("No matching")
            out=call("/api/mcqs/generate",json=dict(slide_id=n,num_questions=3,difficulty="medium"))
            assert out["num_generated"]>0
            quiz=call("/api/quizzes/create",json=dict(slide_id=n,title="Machine learning",num_questions=2))
            q="/api/quizzes/"+str(quiz["id"])
            call(q+"/start")
            questions=call(q,"get")["questions"]
            for row in questions:call(q+"/submit-answer",json=dict(question_id=row["id"],answer="B"))
            call(q+"/complete",json=dict(time_taken=12))
            assert call(q,"get")["is_completed"]
            print("Passed document Q&A and quiz tests.")

if __name__=="__main__":run()
