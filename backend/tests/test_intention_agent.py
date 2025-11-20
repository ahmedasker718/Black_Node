from backend.agents.intention_agent import IntentionAgent


def test_intention_basic():
    ia = IntentionAgent()
    res = ia.analyze_intent("Create login API with JWT")
    assert isinstance(res, dict)
    assert "intent" in res
    assert "missing_info" in res


def test_intention_with_context():
    ia = IntentionAgent()
    context = {"language": "python", "complexity": "large", "past_user_habits": ["uses_jwt"]}
    res = ia.analyze_intent("Create login API with JWT", context)
    assert res["context_summary"]["language"] == "python"
    assert "Which auth method? (JWT/session/OAuth)" in res["missing_info"]
