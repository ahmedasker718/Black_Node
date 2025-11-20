"""
Unified Reasoning Protocol (URP) helper.

This module provides a simple URPMixin that agents can use to
standardize the 5-step reasoning pipeline:
 1) Context Understanding
 2) Goal Identification
 3) Risks Check
 4) Decision / Action
 5) Why Summary

Agents should call `run_urp(task, context)` to get a standardized
response envelope and ensure consistent behavior.
"""
from typing import Dict, Any, Callable


class URPMixin:
    def context_understanding(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        # lightweight default: attach task & context summary
        return {'task_summary': str(task.get('action', task.get('type', 'unknown'))), 'context_keys': list(context.keys())}

    def identify_goal(self, task: Dict[str, Any], ctx_summary: Dict[str, Any]) -> Dict[str, Any]:
        return {'goal': task.get('goal') or task.get('action') or 'unknown'}

    def risks_check(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        # default minimal checks
        risks = []
        if task.get('action') == 'apply_patch' and not task.get('dry_run', True):
            risks.append('non_dry_run_modify')
        return {'risks': risks}

    def decide(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        # default decision: pass through with recommended flags
        return {'decision': 'approve' if not self.risks_check(task, context).get('risks') else 'review'}

    def why_summary(self, task: Dict[str, Any], context: Dict[str, Any]) -> str:
        # single-line explanation
        goal = task.get('goal') or task.get('action')
        return f"Action: {goal} — follows URP pipeline"

    def run_urp(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        cu = self.context_understanding(task, context)
        g = self.identify_goal(task, cu)
        r = self.risks_check(task, context)
        d = self.decide(task, context)
        why = self.why_summary(task, context)
        return {'context': cu, 'goal': g, 'risks': r, 'decision': d, 'why': why}
