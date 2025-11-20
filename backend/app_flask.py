from flask import Flask, request, jsonify
from backend.agents.core_agent import CoreAgent
from backend.agents.intention_agent import IntentionAgent
from backend.agents.spec_agent import SpecAgent
from backend.agents.security_agent import SecurityAgent
from backend.agents.performance_agent import PerformanceAgent
from backend.agents.planner_agent import PlannerAgent
from backend.agents.testing_agent import TestingAgent
from backend.agents.devops_agent import DevOpsAgent
from backend.agents.thinking_agent import ThinkingAgent
import os

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")

app = Flask(__name__)

core_agent = CoreAgent(rabbitmq_host=RABBITMQ_HOST)
intention_agent = IntentionAgent()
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

@app.route("/", methods=["GET"])
def read_root():
    return jsonify({"message": "BlackNode Backend is running!"})

@app.route("/execute", methods=["POST"])
def execute_task():
    data = request.get_json(force=True)
    task_name = data.get("task_name", "")
    details = data.get("details", {})
    intent = intention_agent.analyze_intent(task_name, details)
    enriched_task = {"task_name": task_name, "details": details, "intention": intent}
    spec = spec_agent.generate_spec(enriched_task)
    enriched_task["spec"] = spec
    security_findings = security_agent.scan(enriched_task)
    enriched_task["security"] = security_findings
    perf = performance_agent.analyze_performance(enriched_task)
    enriched_task["performance"] = perf
    result = core_agent.execute_task(enriched_task)
    plan = planner_agent.create_plan(spec, intent)
    enriched_task["plan"] = plan
    return jsonify({
        "intention": intent,
        "spec": spec,
        "security": security_findings,
        "performance": perf,
        "plan": plan,
        "result": result,
    })

@app.route("/intent", methods=["POST"])
def analyze_intent():
    data = request.get_json(force=True)
    text = data.get("text", "")
    context = data.get("context", {})
    intent = intention_agent.analyze_intent(text, context)
    return jsonify({"intention": intent})


@app.route("/planner", methods=["POST"])
def create_plan():
    data = request.get_json(force=True)
    intent = data.get("intent", {})
    spec = data.get("spec", {})
    context = data.get("context", {})
    plan = planner_agent.create_plan(spec, intent, context)
    return jsonify({"plan": plan})

@app.route("/generate-tests", methods=["POST"])
def generate_tests():
    data = request.get_json(force=True)
    spec = spec_agent.generate_spec(data)
    code_context = data.get("details", {}).get("code_context", {})
    tests = testing_agent.generate_tests(spec, code_context)
    quality = testing_agent.validate_test_quality(tests)
    return jsonify({
        "tests": tests,
        "quality_metrics": quality
    })

@app.route("/generate-devops", methods=["POST"])
def generate_devops():
    data = request.get_json(force=True)
    spec = data.get("details", {}).get("spec", {})
    code_context = data.get("details", {}).get("code_context", {})
    dockerfile = devops_agent.generate_dockerfile(spec, code_context)
    services = data.get("details", {}).get("services", [])
    docker_compose = devops_agent.generate_docker_compose(services) if services else None
    platform = data.get("details", {}).get("ci_platform", "github_actions")
    ci_cd = devops_agent.generate_ci_pipeline(platform, spec)
    k8s = devops_agent.generate_kubernetes_manifests(spec)
    strategy = devops_agent.suggest_deployment_strategy(spec)
    return jsonify({
        "dockerfile": dockerfile,
        "docker_compose": docker_compose,
        "ci_cd_pipeline": ci_cd,
        "kubernetes": k8s,
        "deployment_strategy": strategy
    })

@app.route("/agents/thinking/reason", methods=["POST"])
def thinking_reason():
    data = request.get_json(force=True)
    result = thinking_agent.reason(
        intent=data.get("intent", {}),
        spec=data.get("spec", {}),
        plan=data.get("plan", {}),
        graph=data.get("graph", {}),
        context=data.get("context", {}),
    )
    return jsonify(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
