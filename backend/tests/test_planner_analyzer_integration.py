import os
import pytest
from backend.agents.planner_agent import PlannerAgent
from backend.agents.analyzer_agent import AnalyzerAgent

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

def setup_module(module):
    # Optionally: clear test data from Neo4j before running
    agent = AnalyzerAgent(neo4j_uri=NEO4J_URI, neo4j_user=NEO4J_USER, neo4j_password=NEO4J_PASSWORD)
    with agent.driver.session() as session:
        session.run("MATCH (n:Node) DETACH DELETE n")
    agent.close()

def test_planner_queries_analyzer_dependencies():
    analyzer = AnalyzerAgent(neo4j_uri=NEO4J_URI, neo4j_user=NEO4J_USER, neo4j_password=NEO4J_PASSWORD)
    # Insert a simple dependency graph: foo() -> bar()
    with analyzer.driver.session() as session:
        session.run("""
            MERGE (a:Node {type: 'Function', name: 'foo', file: 'test.py'})
            MERGE (b:Node {type: 'Function', name: 'bar', file: 'test.py'})
            MERGE (a)-[:DEPENDS_ON]->(b)
        """)
    planner = PlannerAgent(analyzer_agent=analyzer)
    context = {"dependency_query": {"symbol": "bar", "file": "test.py"}}
    plan = planner.create_plan({"title": "Test"}, {"intent": "test"}, context)
    steps = plan["steps"]
    found = any("foo" in str(step) for step in steps)
    assert found, "Planner should include dependency info from AnalyzerAgent"
    analyzer.close()
