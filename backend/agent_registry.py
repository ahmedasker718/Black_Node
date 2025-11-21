"""
Agent Registry for BlackNode

- Dynamically loads all agents from backend/agents/
- Provides lookup by agent name or capability
- Stores metadata for each agent (ID, config, capabilities)
- Supports orchestrator and dynamic loading/hot-swapping
"""
import importlib
import os
import inspect
from typing import Dict, Type, Any, List

AGENTS_PATH = os.path.join(os.path.dirname(__file__), 'agents')

class AgentMetadata:
    def __init__(self, agent_id: str, cls: Type, capabilities: List[str], config: Dict[str, Any]):
        self.agent_id = agent_id
        self.cls = cls
        self.capabilities = capabilities
        self.config = config

class AgentRegistry:
    def __init__(self):
        self.agents: Dict[str, AgentMetadata] = {}
        self._load_agents()

    def _load_agents(self):
        for filename in os.listdir(AGENTS_PATH):
            if filename.endswith('_agent.py'):
                module_name = f"backend.agents.{filename[:-3]}"
                try:
                    module = importlib.import_module(module_name)
                    for name, obj in inspect.getmembers(module, inspect.isclass):
                        if name.endswith('Agent') and hasattr(obj, 'execute_task'):
                            agent_id = getattr(obj, 'agent_id', name.lower())
                            capabilities = getattr(obj, 'capabilities', [name])
                            config = getattr(obj, 'config', {})
                            self.agents[agent_id] = AgentMetadata(agent_id, obj, capabilities, config)
                except Exception as e:
                    print(f"Failed to load agent from {filename}: {e}")

    def get_agent(self, name: str) -> Any:
        meta = self.agents.get(name)
        if meta:
            return meta.cls()
        return None

    def find_agents_by_capability(self, capability: str) -> List[Any]:
        return [meta.cls() for meta in self.agents.values() if capability in meta.capabilities]

    def get_metadata(self, name: str) -> Dict[str, Any]:
        meta = self.agents.get(name)
        if meta:
            return {
                "agent_id": meta.agent_id,
                "capabilities": meta.capabilities,
                "config": meta.config
            }
        return {}

# Usage example:
# registry = AgentRegistry()
# agent = registry.get_agent('planneragent')
# agents_with_planning = registry.find_agents_by_capability('planning')
