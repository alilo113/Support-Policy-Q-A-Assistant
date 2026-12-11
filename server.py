from fastapi import FastAPI, HTTPException
from retrieval import answer_fintech_support_question
from pydantic import BaseModel

app = FastAPI()

class promptSchema(BaseModel):
    prompt: str

@app.post("/question")
def question_handler(payload: promptSchema):
    try:
        response = answer_fintech_support_question(question=payload.prompt)
        return {"response": response}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))