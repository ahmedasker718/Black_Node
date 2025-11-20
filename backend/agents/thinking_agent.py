"""Thinking / Meta-Reasoning Agent scaffold.

This agent implements a small URP-aware scaffold that accepts an intent, spec,
plan, project graph and context, and returns a structured reasoning result:

{
  "refined_intent": {...},
  "refined_spec": {...},
  "optimized_plan": {...},
  "risks": [...],
  "alternatives": [...],
  "trace": "..."
}

The implementation here is intentionally lightweight and deterministic — it is
meant as a starting point to plug into the rest of the system and to be
replaced or extended with real model-backed reasoning later.
"""
from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

try:
    # URP mixin lives in backend/urp.py — use if available
    from backend.urp import URPMixin
except Exception:
    URPMixin = object  # fallback if URP not present during early development

logger = logging.getLogger(__name__)


class ThinkingAgent(URPMixin):
    """A small meta-reasoning agent scaffold.

    Responsibilities:
    - Validate incoming payload shape.
    - Apply lightweight deterministic heuristics to "refine" intent/spec/plan.
    - Produce a reasoning trace that can be inspected in logs or stored in memory.
    - Provide a stable `reason(...)` API for other agents (Planner, Spec) to call.
    """

    def __init__(self, name: str = "thinking_agent"):
        self.name = name
        super_init = getattr(super(), "__init__", None)
        if callable(super_init):
            try:
                super_init()  # initialize URP mixin if present
            except Exception:
                pass

    def reason(
        self,
        intent: Dict[str, Any],
        spec: Dict[str, Any],
        plan: Dict[str, Any],
        graph: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Run meta-reasoning on the provided inputs and return a structured
        result.

        This is a deterministic, lightweight placeholder implementing simple
        validations and heuristics:
        - If intent is terse, expand with a minimal template.
        - If plan is empty, generate a simple fallback plan.
        - Compute a tiny risk list based on missing fields.
        - Return a short human-readable trace describing the actions taken.
        """
        ctx = context or {}
        trace_steps: List[str] = []

        # Basic validation
        if not isinstance(intent, dict):
            trace_steps.append("invalid_intent_type: expected dict")
            intent = {"raw": str(intent)}

        if not isinstance(spec, dict):
            trace_steps.append("invalid_spec_type: expected dict")
            spec = {}

        if not isinstance(plan, dict):
            trace_steps.append("invalid_plan_type: expected dict")
            plan = {}

        # Heuristic: ensure intent has a 'goal' field
        if "goal" not in intent or not intent.get("goal"):
            inferred_goal = self._infer_goal_from_spec_or_plan(spec, plan)
            intent["goal"] = inferred_goal
            trace_steps.append(f"inferred_goal: {inferred_goal}")

        # Heuristic: ensure spec contains acceptance_criteria
        if "acceptance_criteria" not in spec:
            spec["acceptance_criteria"] = ["No explicit criteria provided"]
            trace_steps.append("added_default_acceptance_criteria")

        # Heuristic: create a minimal plan if none provided
        if not plan:
            plan = {"steps": [{"id": "step-1", "action": "analyze", "target": "project"}]}
            trace_steps.append("generated_fallback_plan")

        # Very small risk analysis: missing critical inputs
        risks: List[str] = []
        if not graph:
            risks.append("missing_project_graph: shallow analysis only")
            trace_steps.append("risk_detected: missing_project_graph")

        if not spec.get("acceptance_criteria"):
            risks.append("no_acceptance_criteria")

        # Alternatives: propose a simple alternative plan ordering
        alternatives = [
            {"label": "safe-first", "plan": [{"action": "tests", "priority": "high"}]},
            {"label": "fast-path", "plan": [{"action": "apply_small_patch", "priority": "low"}]},
        ]

        optimized_plan = self._optimize_plan(plan, graph)
        trace = " -> ".join(trace_steps) if trace_steps else "no_changes"

        result = {
            "refined_intent": intent,
            "refined_spec": spec,
            "optimized_plan": optimized_plan,
            "risks": risks,
            "alternatives": alternatives,
            "trace": trace,
            "meta": {"agent": self.name, "context": ctx},
        }

        logger.debug("ThinkingAgent.reason result: %s", result)
        return result

    def _infer_goal_from_spec_or_plan(self, spec: Dict[str, Any], plan: Dict[str, Any]) -> str:
        # Very simple extractor: look for obvious keys
        if spec.get("title"):
            return f"Implement: {spec['title']}"
        if plan.get("steps") and isinstance(plan["steps"], list):
            first = plan["steps"][0]
            return f"{first.get('action', 'execute')} {first.get('target', '')}".strip()
        return "Clarify goal"

    def _optimize_plan(self, plan: Dict[str, Any], graph: Dict[str, Any]) -> Dict[str, Any]:
        # Placeholder: annotate plan with a simple score and mark as optimized
        optimized = dict(plan)
        optimized.setdefault("meta", {})["score"] = 0.5
        optimized["meta"]["notes"] = "heuristic-optimized"
        return optimized


def cli_demo():
    import argparse

    p = argparse.ArgumentParser(description="ThinkingAgent CLI demo")
    p.add_argument("--payload", help="JSON payload file containing intent/spec/plan/graph/context", required=False)
    args = p.parse_args()

    agent = ThinkingAgent()
    if args.payload:
        with open(args.payload, "r") as fh:
            payload = json.load(fh)
    else:
        payload = {
            "intent": {"raw": "Refactor authentication flow"},
            "spec": {"title": "Refactor auth"},
            "plan": {},
            "graph": {},
            "context": {"user": "dev"},
        }

    out = agent.reason(
        intent=payload.get("intent", {}),
        spec=payload.get("spec", {}),
        plan=payload.get("plan", {}),
        graph=payload.get("graph", {}),
        context=payload.get("context", {}),
    )

    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    cli_demo()
