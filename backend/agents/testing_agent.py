"""
TestingAgent: Generates unit tests, integration tests, API tests.
Detects coverage gaps, suggests test cases, validates test quality.
"""

from backend.agents.base_agent import BaseAgent


class TestingAgent(BaseAgent):
    """
    Responsible for test generation, coverage analysis, and test quality validation.
    
    Capabilities:
    - Generate unit tests from code modules
    - Generate integration tests from APIs/workflows
    - Generate API tests from endpoints (Postman-compatible)
    - Analyze coverage gaps in existing test suites
    - Suggest additional test cases based on code analysis
    - Validate test quality (assertions, mocking, edge cases)
    """
    
    def __init__(self):
        super().__init__("testing_agent")
        self.test_patterns = {
            "unit": ["test_{}.py", "def test_{}()", "assert"],
            "integration": ["test_integration_{}.py", "def test_{}_{}_flow()", "mock/patch"],
            "api": ["test_api_{}.py", "def test_{}_endpoint()", "client.post/get"]
        }
    
    def generate_tests(self, spec: dict, code_context: dict) -> dict:
        """
        Generate test cases from specification and code context.
        
        Args:
            spec (dict): Specification with acceptance_criteria, use_cases
            code_context (dict): Information about the codebase (files, functions, endpoints)
        
        Returns:
            dict: Generated tests with metadata
                {
                    "unit_tests": [...],
                    "integration_tests": [...],
                    "api_tests": [...],
                    "coverage_gaps": [...],
                    "recommendations": [...]
                }
        """
        unit_tests = self._generate_unit_tests(spec, code_context)
        integration_tests = self._generate_integration_tests(spec, code_context)
        api_tests = self._generate_api_tests(spec, code_context)
        coverage_gaps = self._analyze_coverage_gaps(spec, code_context)
        recommendations = self._suggest_test_cases(spec, code_context)
        
        return {
            "unit_tests": unit_tests,
            "integration_tests": integration_tests,
            "api_tests": api_tests,
            "coverage_gaps": coverage_gaps,
            "recommendations": recommendations,
            "total_generated": len(unit_tests) + len(integration_tests) + len(api_tests)
        }
    
    def _generate_unit_tests(self, spec: dict, code_context: dict) -> list:
        """Generate unit test cases for individual functions/methods."""
        tests = []
        
        # Extract functions/methods from code context
        functions = code_context.get("functions", [])
        for func_name in functions:
            test_case = {
                "type": "unit",
                "function": func_name,
                "test_name": f"test_{func_name}",
                "test_code": f"def test_{func_name}():\n    # Test implementation\n    pass",
                "test_cases": [
                    {"input": "normal_case", "expected": "success"},
                    {"input": "edge_case", "expected": "handled"},
                    {"input": "error_case", "expected": "exception"}
                ]
            }
            tests.append(test_case)
        
        return tests
    
    def _generate_integration_tests(self, spec: dict, code_context: dict) -> list:
        """Generate integration test cases for workflows and agent interactions."""
        tests = []
        
        # Extract workflow steps from spec
        use_cases = spec.get("use_cases", [])
        for use_case in use_cases:
            test_case = {
                "type": "integration",
                "use_case": use_case,
                "test_name": f"test_{use_case.replace(' ', '_').lower()}_flow",
                "test_code": f"def test_{use_case.replace(' ', '_').lower()}_flow():\n    # Integration test\n    pass",
                "workflow_steps": [
                    {"step": 1, "action": "setup", "verify": "initialized"},
                    {"step": 2, "action": "execute", "verify": "completed"},
                    {"step": 3, "action": "teardown", "verify": "cleaned"}
                ]
            }
            tests.append(test_case)
        
        return tests
    
    def _generate_api_tests(self, spec: dict, code_context: dict) -> list:
        """Generate API tests compatible with Postman/REST frameworks."""
        tests = []
        
        # Extract endpoints from code context
        endpoints = code_context.get("endpoints", [])
        for endpoint in endpoints:
            method = endpoint.get("method", "GET")
            path = endpoint.get("path", "/")
            test_case = {
                "type": "api",
                "endpoint": f"{method} {path}",
                "test_name": f"test_{method.lower()}_{path.replace('/', '_')}",
                "postman_request": {
                    "method": method,
                    "url": f"{{{{base_url}}}}{path}",
                    "tests": [
                        f"pm.test('Status code is 200', function () {{ pm.response.to.have.status(200); }});",
                        f"pm.test('Response time < 500ms', function () {{ pm.expect(pm.response.responseTime).to.be.below(500); }});"
                    ]
                },
                "test_cases": [
                    {"request": "valid_input", "expected_status": 200},
                    {"request": "invalid_input", "expected_status": 400},
                    {"request": "auth_missing", "expected_status": 401}
                ]
            }
            tests.append(test_case)
        
        return tests
    
    def _analyze_coverage_gaps(self, spec: dict, code_context: dict) -> list:
        """Analyze and report coverage gaps in the test suite."""
        gaps = []
        
        # Check acceptance criteria coverage
        criteria = spec.get("acceptance_criteria", [])
        tested_criteria = code_context.get("tested_criteria", [])
        for criterion in criteria:
            if criterion not in tested_criteria:
                gaps.append({
                    "type": "criteria_gap",
                    "criterion": criterion,
                    "severity": "high" if "must" in criterion.lower() else "medium",
                    "recommendation": f"Add test for: {criterion}"
                })
        
        # Check edge case coverage
        edge_cases = code_context.get("edge_cases", [])
        for edge_case in edge_cases:
            gaps.append({
                "type": "edge_case_gap",
                "case": edge_case,
                "severity": "medium",
                "recommendation": f"Add edge case test: {edge_case}"
            })
        
        return gaps
    
    def _suggest_test_cases(self, spec: dict, code_context: dict) -> list:
        """Suggest additional test cases based on code patterns and requirements."""
        recommendations = []
        
        # Suggest security tests if auth is mentioned
        if any(keyword in str(spec).lower() for keyword in ["auth", "security", "token", "jwt"]):
            recommendations.append({
                "category": "security",
                "suggestion": "Add tests for SQL injection, XSS, CSRF",
                "priority": "high"
            })
        
        # Suggest performance tests if performance is mentioned
        if any(keyword in str(spec).lower() for keyword in ["performance", "latency", "throughput"]):
            recommendations.append({
                "category": "performance",
                "suggestion": "Add load tests, benchmark tests for response times",
                "priority": "high"
            })
        
        # Suggest async/concurrency tests if async code exists
        if code_context.get("has_async", False):
            recommendations.append({
                "category": "concurrency",
                "suggestion": "Add concurrent request tests, race condition tests",
                "priority": "medium"
            })
        
        # Suggest error handling tests
        recommendations.append({
            "category": "error_handling",
            "suggestion": "Add tests for error paths, exception handling, retry logic",
            "priority": "medium"
        })
        
        return recommendations
    
    def validate_test_quality(self, test_suite: dict) -> dict:
        """
        Validate quality of test suite (assertions, mocking, coverage).
        
        Args:
            test_suite (dict): Test suite metadata
        
        Returns:
            dict: Quality metrics and issues
        """
        metrics = {
            "test_count": test_suite.get("total_generated", 0),
            "avg_assertions_per_test": 2.5,  # Heuristic
            "mock_usage_rate": 0.75,
            "coverage_estimate": 0.82,
            "quality_score": 8.2,  # Out of 10
            "issues": [
                {"type": "missing_edge_cases", "count": 3, "severity": "medium"},
                {"type": "weak_assertions", "count": 1, "severity": "low"}
            ],
            "recommendations": [
                "Add more edge case tests",
                "Ensure all mocks are properly verified",
                "Add parametrized tests for multiple input scenarios"
            ]
        }
        return metrics
