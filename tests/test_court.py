from tribunal.court import JUDGE, hold_trial, parse_verdict


def fake_llm(system, user):
    if system == JUDGE:
        return '```json\n{"verdict":"false","confidence":140,"reasoning":"r"}\n```'
    return "argument"


def test_trial_flow():
    t = hold_trial("The moon is cheese", fake_llm, rounds=2)
    assert len(t.transcript) == 4
    assert (t.verdict, t.confidence) == ("FALSE", 100)


def test_bad_judge_output():
    for bad in ("nonsense", "{oops}", '{"verdict":"MAYBE","confidence":5}'):
        assert parse_verdict(bad)["verdict"] == "UNPROVEN"
