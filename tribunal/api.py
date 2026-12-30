from fastapi import FastAPI, HTTPException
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


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


PAGE = """<!doctype html><meta charset="utf-8"><title>LLM Tribunal</title>
<style>body{font:16px system-ui;max-width:700px;margin:40px auto;padding:0 16px}
input{width:75%;padding:8px}button{padding:8px 14px}pre{white-space:pre-wrap}</style>
<h1>&#9878;&#65039; LLM Tribunal</h1>
<input id="c" placeholder="Put a claim on trial..."> <button id="b">Start</button><pre id="o"></pre>
<script>
b.onclick = async () => {
  b.disabled = true; o.textContent = "Court is in session...";
  try {
    const r = await fetch("/trial", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({claim: c.value})});
    const d = await r.json();
    o.textContent = r.ok
      ? d.transcript.map(t => t.role + ": " + t.text).join("\\n\\n") +
        "\\n\\nVERDICT: " + d.verdict + " (" + d.confidence + "%)\\n" + d.reasoning
      : "Error: " + JSON.stringify(d.detail);
  } catch (e) { o.textContent = "Error: " + e; }
  b.disabled = false;
};
</script>"""
