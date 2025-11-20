from fastapi import FastAPI, Request, HTTPException, status, Depends
from backend.agents.core_agent import CoreAgent
from backend.agents.intention_agent import IntentionAgent
from backend.agents.spec_agent import SpecAgent
from backend.agents.security_agent import SecurityAgent
from backend.agents.performance_agent import PerformanceAgent
from backend.agents.planner_agent import PlannerAgent
from backend.agents.testing_agent import TestingAgent
from backend.agents.devops_agent import DevOpsAgent
from pydantic import BaseModel
from backend.agents.thinking_agent import ThinkingAgent
import os

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")

app = FastAPI()

# Simple API key authentication
def api_key_auth(request: Request):
    API_KEY = os.getenv("BACKEND_API_KEY")
    # If no API key is configured, disable API key checks (useful for tests/local dev)
    if not API_KEY:
        return True
    key = request.headers.get("x-api-key")
    if key != API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
    return True

core_agent = CoreAgent(rabbitmq_host=RABBITMQ_HOST)
intention_agent = IntentionAgent()
# Only instantiate concrete agents (TestingAgent, DevOpsAgent are abstract unless execute_task is implemented)
spec_agent = SpecAgent()
security_agent = SecurityAgent()
performance_agent = PerformanceAgent()
planner_agent = PlannerAgent()
try:
    testing_agent = TestingAgent()
except TypeError:
    from types import SimpleNamespace
    testing_agent = SimpleNamespace(generate_tests=lambda *a, **kw: {}, validate_test_quality=lambda *a, **kw: {})

try:
    devops_agent = DevOpsAgent()
except TypeError:
    from types import SimpleNamespace
    devops_agent = SimpleNamespace(
        generate_dockerfile=lambda *a, **kw: {},
        generate_docker_compose=lambda *a, **kw: {},
        generate_ci_pipeline=lambda *a, **kw: {},
        generate_kubernetes_manifests=lambda *a, **kw: {},
        suggest_deployment_strategy=lambda *a, **kw: {}
    )
thinking_agent = ThinkingAgent()
# Further endpoints for agent management, Project Graph, etc. will be added here.

# --- Thinking/Meta-Reasoning Agent API ---
from fastapi import Body
from typing import Any, Dict

class ThinkingRequest(BaseModel):
    intent: Dict[str, Any]
    spec: Dict[str, Any]
    plan: Dict[str, Any]
    graph: Dict[str, Any]
    context: Dict[str, Any] = {}

@app.post("/agents/thinking/reason")
async def thinking_reason(req: ThinkingRequest = Body(...), auth=Depends(api_key_auth)):
    """
    Meta-Reasoning endpoint: POST /agents/thinking/reason
    Accepts: {intent, spec, plan, graph, context}
    Returns: {refined_intent, refined_spec, optimized_plan, risks, alternatives, trace, meta}
    """
    result = thinking_agent.reason(
        intent=req.intent,
        spec=req.spec,
        plan=req.plan,
        graph=req.graph,
        context=req.context,
    )
    return result


class Task(BaseModel):
    task_name: str
    details: dict = {}


class IntentRequest(BaseModel):
    text: str
    context: dict = {}


@app.get("/")
async def read_root(auth=Depends(api_key_auth)):
    return {"message": "BlackNode Backend is running!"}


@app.post("/execute")
async def execute_task(task: Task, auth=Depends(api_key_auth)):
    """
    Endpoint to send tasks to the BlackNode Core agent.

    Flow:
    1. Analyze user intent using `IntentionAgent` to enrich the task.
    2. Pass the enriched task to `CoreAgent` which publishes to the queue.
    """
    # 1) Enrich with structured intent
    intent = intention_agent.analyze_intent(task.task_name, task.details)

    # 2) Build enriched task payload
    enriched_task = task.dict()
    enriched_task["intention"] = intent

    # 3) Generate a spec from the intention (SpecAgent)
    spec = spec_agent.generate_spec(enriched_task)
    enriched_task["spec"] = spec

    # 4) Run a security scan (SecurityAgent)
    security_findings = security_agent.scan(enriched_task)
    enriched_task["security"] = security_findings

    # 5) Optional: run a performance analysis suggestion pass
    perf = performance_agent.analyze_performance(enriched_task)
    enriched_task["performance"] = perf

    # 6) Execute via core agent (which publishes to MQ)
    result = core_agent.execute_task(enriched_task)

    # 7) Planner: create an execution plan from spec + intention
    plan = planner_agent.create_plan(spec, intent)
    enriched_task["plan"] = plan

    # Return enriched outputs and publish result for visibility
    return {
        "intention": intent,
        "spec": spec,
        "security": security_findings,
        "performance": perf,
        "plan": plan,
        "result": result,
    }


@app.post("/intent")
async def analyze_intent(req: IntentRequest, auth=Depends(api_key_auth)):
    """Dedicated endpoint to test intention analysis independently.

    Returns the structured intent produced by the IntentionAgent.
    """
    intent = intention_agent.analyze_intent(req.text, req.context)
    return {"intention": intent}


class PlannerRequest(BaseModel):
    intent: Dict[str, Any]
    spec: Dict[str, Any]
    context: Dict[str, Any] = {}


@app.post("/planner")
async def create_plan(req: PlannerRequest, auth=Depends(api_key_auth)):
    """Create a plan from provided intent and spec using the PlannerAgent.

    Accepts: {intent: {...}, spec: {...}, context?: {...}}
    Returns: {plan: {...}}
    """
    # PlannerAgent expects (spec, intention, context)
    plan = planner_agent.create_plan(req.spec, req.intent, req.context)
    return {"plan": plan}


@app.post("/generate-tests")
async def generate_tests(task: Task, auth=Depends(api_key_auth)):
    """
    Endpoint to generate test cases using TestingAgent.
    
    Analyzes the task spec and code context to generate unit, integration, and API tests.
    """
    # Generate spec first
    spec = spec_agent.generate_spec(task.dict())
    
    # Extract code context from task details
    code_context = task.details.get("code_context", {})
    
    # Generate tests
    tests = testing_agent.generate_tests(spec, code_context)
    
    # Validate test quality
    quality = testing_agent.validate_test_quality(tests)
    
    return {
        "tests": tests,
        "quality_metrics": quality
    }


@app.post("/generate-devops")
async def generate_devops(task: Task, auth=Depends(api_key_auth)):
    """
    Endpoint to generate DevOps configurations using DevOpsAgent.
    
    Generates Dockerfile, Docker Compose, CI/CD pipelines, and Kubernetes manifests.
    """
    spec = task.details.get("spec", {})
    code_context = task.details.get("code_context", {})
    services = task.details.get("services", [])
    
    # Generate Dockerfile
    dockerfile = devops_agent.generate_dockerfile(spec, code_context)
    
    # Generate Docker Compose if services specified
    docker_compose = devops_agent.generate_docker_compose(services) if services else None
    
    # Generate CI/CD pipeline
    platform = task.details.get("ci_platform", "github_actions")
    ci_cd = devops_agent.generate_ci_pipeline(platform, spec)
    
    # Generate Kubernetes manifests
    k8s = devops_agent.generate_kubernetes_manifests(spec)
    
    # Suggest deployment strategy
    strategy = devops_agent.suggest_deployment_strategy(spec)
    
    return {
        "dockerfile": dockerfile,
        "docker_compose": docker_compose,
        "ci_cd_pipeline": ci_cd,
        "kubernetes": k8s,
        "deployment_strategy": strategy
    }

# Further endpoints for agent management, Project Graph, etc. will be added here.
