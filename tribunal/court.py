import json
import re
from dataclasses import asdict, dataclass
from typing import Callable

Model = Callable[[str, str], str]

PROSECUTOR = "You argue that the claim is FALSE. Be sharp, under 150 words. Never invent sources."
DEFENDER = "You argue that the claim is TRUE. Be sharp, under 150 words. Never invent sources."
JUDGE = (
    "You are an impartial judge. Weigh the logic and evidence, not the rhetoric. "
    'Reply with JSON only: {"verdict": "TRUE" | "FALSE" | "UNPROVEN", '
    '"confidence": 0-100, "reasoning": "...", "weakest_argument": "..."}'
)


@dataclass
class Trial:
    claim: str
    transcript: list
    verdict: str
    confidence: int
    reasoning: str
    weakest_argument: str

    def to_dict(self):
        return asdict(self)


def parse_verdict(text: str) -> dict:
    """Pull the JSON ruling out of a model reply; fall back to UNPROVEN."""
    fallback = {"verdict": "UNPROVEN", "confidence": 0,
                "reasoning": "The judge's reply could not be parsed.", "weakest_argument": ""}
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return fallback
    try:
        data = json.loads(match.group())
        verdict = str(data["verdict"]).upper()
        confidence = max(0, min(100, int(data["confidence"])))
    except (ValueError, KeyError, TypeError):
        return fallback
    if verdict not in {"TRUE", "FALSE", "UNPROVEN"}:
        return fallback
    return {"verdict": verdict, "confidence": confidence,
            "reasoning": str(data.get("reasoning", "")),
            "weakest_argument": str(data.get("weakest_argument", ""))}


def hold_trial(claim: str, llm: Model, rounds: int = 2) -> Trial:
    transcript = []
    for _ in range(rounds):
        for role, prompt in (("Defender", DEFENDER), ("Prosecutor", PROSECUTOR)):
            history = "\n\n".join(f"{t['role']}: {t['text']}" for t in transcript)
            user = f"Claim: {claim}\n\nDebate so far:\n{history or '(none)'}\n\nYour turn. Rebut your opponent if they have spoken."
            transcript.append({"role": role, "text": llm(prompt, user)})
    history = "\n\n".join(f"{t['role']}: {t['text']}" for t in transcript)
    ruling = parse_verdict(llm(JUDGE, f"Claim: {claim}\n\nDebate:\n{history}"))
    return Trial(claim=claim, transcript=transcript, **ruling)
