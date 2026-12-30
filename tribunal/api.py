from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .court import hold_trial
from .llm import LLM, LLMError

app = FastAPI(title="LLM Tribunal")


class Case(BaseModel):
    claim: str = Field(min_length=3, max_length=500)
    rounds: int = Field(2, ge=1, le=3)


@app.post("/trial")
def trial(case: Case):
    try:
        return hold_trial(case.claim, LLM(), case.rounds).to_dict()
    except LLMError as e:
        raise HTTPException(502, str(e))


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))
