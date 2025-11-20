import json
import pytest

from backend.mq import MessageQueue


class DummyChannel:
    def __init__(self):
        self.published = []

    def basic_publish(self, exchange, routing_key, body, properties=None):
        # simulate publishing by storing the message
        self.published.append((exchange, routing_key, body))


class DummyConnection:
    def __init__(self, channel):
        self._channel = channel

    def channel(self):
        return self._channel

    def close(self):
        pass


class DummyPika:
    def __init__(self, conn):
        self._conn = conn

    class BlockingConnection:
        def __init__(self, params):
            # we'll be monkeypatched in tests
            raise RuntimeError("Should be monkeypatched")


def test_messagequeue_publish(monkeypatch):
    channel = DummyChannel()
    conn = DummyConnection(channel)

    # monkeypatch pika.BlockingConnection to return our dummy connection
    import backend.mq as mq_module

    def fake_blocking_connection(params):
        return conn

    monkeypatch.setattr(mq_module.pika, "BlockingConnection", fake_blocking_connection)

    mq = MessageQueue(host="localhost")
    published, error = mq.publish({"task": "do_it"}, queue="unit_test_queue")
    assert published is True
    assert error is None
    # ensure the channel recorded a publish
    assert len(channel.published) == 1
    exchange, routing_key, body = channel.published[0]
    assert routing_key == "unit_test_queue"
    # body should be valid JSON
    payload = json.loads(body)
    assert payload["task"] == "do_it"
