"""
Documentation Generator for BlackNode Agents

- Extracts metadata, docstrings, I/O, and examples from each agent
- Generates Markdown docs in docs/agents/<agent_name>.md
- Generates JSON schema files in docs/agents/<agent_name>.json
- Syncs docs with agent_registry
"""
import os
import json
import inspect
from agent_registry import AgentRegistry

DOCS_PATH = os.path.join(os.path.dirname(__file__), '../docs/agents')

class DocumentationGenerator:
    def __init__(self):
        self.registry = AgentRegistry()
        os.makedirs(DOCS_PATH, exist_ok=True)

    def extract_metadata(self, agent_cls):
        docstring = inspect.getdoc(agent_cls) or "No docstring provided."
        capabilities = getattr(agent_cls, 'capabilities', [agent_cls.__name__])
        config = getattr(agent_cls, 'config', {})
        inputs = getattr(agent_cls, 'inputs', {})
        outputs = getattr(agent_cls, 'outputs', {})
        example = getattr(agent_cls, 'example', {})
        return {
            "name": agent_cls.__name__,
            "description": docstring,
            "capabilities": capabilities,
            "inputs": inputs,
            "outputs": outputs,
            "example": example,
            "config": config
        }

    def generate_markdown(self, meta):
        md = f"# {meta['name']}\n\n"
        md += f"## Overview\n{meta['description']}\n\n"
        md += "## Capabilities\n" + "\n".join(f"- {c}" for c in meta['capabilities']) + "\n\n"
        md += "## Inputs\n```json\n" + json.dumps(meta['inputs'], indent=2) + "\n```\n\n"
        md += "## Outputs\n```json\n" + json.dumps(meta['outputs'], indent=2) + "\n```\n\n"
        md += "## Example Usage\n```json\n" + json.dumps(meta['example'], indent=2) + "\n```\n\n"
        md += "## Notes\nExtracted automatically from class metadata.\n"
        return md

    def generate_json(self, meta):
        return json.dumps({
            "name": meta['name'],
            "description": meta['description'],
            "capabilities": meta['capabilities'],
            "inputs": meta['inputs'],
            "outputs": meta['outputs'],
            "example": meta['example'],
            "config": meta['config']
        }, indent=2)

    def write_files(self, agent_name, md, js):
        md_path = os.path.join(DOCS_PATH, f"{agent_name}.md")
        js_path = os.path.join(DOCS_PATH, f"{agent_name}.json")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(md)
        with open(js_path, 'w', encoding='utf-8') as f:
            f.write(js)

    def section_for_one(self, agent_name):
        meta = self.registry.get_metadata(agent_name)
        if not meta:
            return None
        agent_cls = self.registry.agents[agent_name].cls
        meta_full = self.extract_metadata(agent_cls)
        md = self.generate_markdown(meta_full)
        js = self.generate_json(meta_full)
        self.write_files(agent_name, md, js)
        return {"markdown": md, "json": js}

    def export_all(self):
        for agent_name in self.registry.agents:
            self.section_for_one(agent_name)

    def validate_doc_structure(self):
        missing = []
        for agent_name in self.registry.agents:
            md_path = os.path.join(DOCS_PATH, f"{agent_name}.md")
            js_path = os.path.join(DOCS_PATH, f"{agent_name}.json")
            if not (os.path.exists(md_path) and os.path.exists(js_path)):
                missing.append(agent_name)
        return missing

    def sync_docs_with_registry(self):
        self.export_all()

# Usage example:
# docgen = DocumentationGenerator()
# docgen.export_all()
