# LLM Tribunal

Put any claim on trial. A Defender agent and a Prosecutor agent debate it, then a Judge agent returns a structured verdict (TRUE / FALSE / UNPROVEN) with a confidence score.

## Features
- Multi-agent debate with rebuttals
- Validated JSON verdicts with a safe fallback
- Works with any OpenAI-compatible API; retries on rate limits
- FastAPI backend, small web UI and CLI
- Tests that run without an API key

## Run it
```bash
pip install -r requirements.txt
export LLM_API_KEY=your_key        # Windows PowerShell: $env:LLM_API_KEY="your_key"
uvicorn tribunal.api:app --reload  # open http://127.0.0.1:8000
python cli.py "Python is faster than C"
python -m pytest
```
Default provider is Groq. Override with `LLM_BASE_URL` and `LLM_MODEL`.

## Limitations
Verdicts come from a language model's knowledge, with no web evidence, so they can be wrong. The confidence score is self-reported, not calibrated.
