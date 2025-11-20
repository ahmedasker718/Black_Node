import ast
import logging
from typing import Dict, Any

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class DocumentationAgent(BaseAgent):
    """
    DocumentationAgent: generates minimal module-level documentation (markdown)
    by extracting docstrings and function/class summaries.
    """

    def __init__(self, agent_id: str = "documentation-agent"):
        super().__init__(agent_id)

    def generate_module_docs(self, file_path: str) -> Dict[str, Any]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                src = f.read()
        except Exception as e:
            return {"error": str(e)}

        try:
            tree = ast.parse(src)
        except Exception as e:
            return {"error": f"parse_error: {e}"}

        docs = [f"# Documentation for {file_path}\n"]
        module_doc = ast.get_docstring(tree)
        if module_doc:
            docs.append(module_doc + "\n")

        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                docs.append(f"## Function: {node.name}\n")
                ds = ast.get_docstring(node)
                docs.append((ds or "No docstring.") + "\n")
            elif isinstance(node, ast.ClassDef):
                docs.append(f"## Class: {node.name}\n")
                ds = ast.get_docstring(node)
                docs.append((ds or "No docstring.") + "\n")

        return {"path": file_path, "markdown": "\n".join(docs)}

    def execute_task(self, task_details: dict) -> dict:
        path = task_details.get('file_path')
        return self.generate_module_docs(path)
