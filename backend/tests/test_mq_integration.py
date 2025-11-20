import json

from backend.agents.core_agent import CoreAgent
from backend.mq import MessageQueue
import backend.rabbitmq_consumer as consumer


class DummyMQ:
    def __init__(self):
        self.published_messages = []

    def publish(self, envelope):
        # Capture the envelope and simulate successful publish
        self.published_messages.append(envelope)
        return True, None


def test_core_publish_and_consume(monkeypatch):
    # Create CoreAgent and replace its MessageQueue with a dummy
    ca = CoreAgent(rabbitmq_host="localhost")
    dummy = DummyMQ()
    ca.mq = dummy

    # Create a sample task that should route to planner
    task = {"task_name": "Create login API", "details": {"language": "python"}, "spec": {"title": "Create login API"}}

    result = ca.execute_task(task)
    assert result["published"] is True
    envelope = result["envelope"]
    assert envelope["type"] == "task.execute"
    assert "id" in envelope
    assert envelope["target"] == "planner"

    # Now simulate the consumer processing the published message
    body = json.dumps(envelope).encode()
    dispatch_result = consumer.process_message(body)
    assert dispatch_result["dispatched_to"] == "planner"
    assert "plan_summary" in dispatch_result
