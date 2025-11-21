from backend.agents.base_agent import BaseAgent

class GeneratorAgent(BaseAgent):
    """
    GeneratorAgent: Generates files, classes, or functions based on input specs.
    """
    def __init__(self, agent_id: str = "generator-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Generate code for a class, function, or file based on input type and fields.
        Input: {"type": "class"|"function"|"file", "name": str, "fields": list, "language": str}
        Output: {"generated_code": str, "summary": str}
        """
        code_type = task_details.get("type", "class")
        name = task_details.get("name", "Entity")
        fields = task_details.get("fields", [])
        language = task_details.get("language", "python")
        # Placeholder logic: generate a simple Python class
        if code_type == "class" and language == "python":
            field_lines = "\n    ".join([f"self.{f} = None" for f in fields])
            code = f"class {name}:\n    def __init__(self):\n    {field_lines if field_lines else 'pass'}"
            summary = f"Generated Python class '{name}' with fields: {fields}."
        else:
            code = f"# {code_type} '{name}' in {language}"
            summary = f"Generated {code_type} stub for '{name}' in {language}."
        return {"generated_code": code, "summary": summary}
