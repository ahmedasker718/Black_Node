import unittest
from backend.agents.devops_agent import DevOpsAgent
from unittest.mock import MagicMock


class MockDevOpsAgent(DevOpsAgent):
    def execute_task(self, *args, **kwargs):
        pass


class TestDevOpsAgent(unittest.TestCase):

    def setUp(self):
        self.agent = MockDevOpsAgent()

    def test_generate_dockerfile_python(self):
        code_context = {
            "language": "python",
            "main_file": "app.py",
            "port": 8000,
            "dependencies_file": "requirements.txt"
        }
        result = self.agent.generate_dockerfile({}, code_context)
        self.assertIn("FROM python:3.10-slim", result["dockerfile"])
        self.assertIn("COPY requirements.txt .", result["dockerfile"])
        self.assertIn("CMD [\"python\", \"app.py\"]", result["dockerfile"])

    def test_generate_dockerfile_nodejs(self):
        code_context = {
            "language": "nodejs",
            "main_file": "server.js",
            "port": 3000,
            "dependencies_file": "package.json"
        }
        result = self.agent.generate_dockerfile({}, code_context)
        self.assertIn("FROM node:18-alpine", result["dockerfile"])
        self.assertIn("COPY package*.json .", result["dockerfile"])
        self.assertIn("CMD [\"npm\", \"start\"]", result["dockerfile"])

    def test_generate_dockerfile_missing_language(self):
        code_context = {
            "main_file": "app.py",
            "port": 8000,
            "dependencies_file": "requirements.txt"
        }
        with self.assertRaises(ValueError):
            self.agent.generate_dockerfile({}, code_context)

    def test_generate_dockerfile_missing_dependencies_file(self):
        code_context = {
            "language": "python",
            "main_file": "app.py",
            "port": 8000
        }
        with self.assertRaises(ValueError):
            self.agent.generate_dockerfile({}, code_context)


if __name__ == "__main__":
    unittest.main()
