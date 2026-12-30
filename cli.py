import sys

from tribunal.court import hold_trial
from tribunal.llm import LLM, LLMError

if len(sys.argv) < 2:
    sys.exit('Usage: python cli.py "your claim"')
try:
    result = hold_trial(" ".join(sys.argv[1:]), LLM())
except LLMError as e:
    sys.exit(str(e))
for turn in result.transcript:
    print(f"\n[{turn['role']}]\n{turn['text']}")
print(f"\nVERDICT: {result.verdict} ({result.confidence}%)\n{result.reasoning}")
