from backend.agents.spec_agent import SpecAgent


def test_spec_basic():
    sa = SpecAgent()
    task = {"task_name": "Create login API", "details": {"path": "/auth"},
            "intention": {"suggested_next_steps": ["Add authentication strategy (JWT/session)"]}}
    spec = sa.generate_spec(task)
    assert isinstance(spec, dict)
    assert "title" in spec
    assert "acceptance_criteria" in spec
    assert any("register" in c.lower() or "login" in c.lower() for c in spec["acceptance_criteria"]) or len(spec["acceptance_criteria"])>0
