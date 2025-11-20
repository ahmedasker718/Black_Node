import json
import logging
import time
from typing import Tuple, Optional

import pika

logging.basicConfig(level=logging.INFO)


class MessageQueue:
    """Simple Message Queue wrapper around pika (RabbitMQ).

    Provides a small retry/connect logic and JSON serialization for messages.
    """

    def __init__(self, host: str = "localhost", queue: str = "task_queue", max_retries: int = 3, retry_delay: float = 2.0):
        self.host = host
        self.queue = queue
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.connection: Optional[pika.BlockingConnection] = None
        self.channel: Optional[pika.adapters.blocking_connection.BlockingChannel] = None

    def connect(self) -> Tuple[bool, Optional[str]]:
        attempts = 0
        while attempts < self.max_retries:
            try:
                self.connection = pika.BlockingConnection(pika.ConnectionParameters(host=self.host))
                self.channel = self.connection.channel()
                # Some test doubles may not implement `queue_declare` (they only
                # provide `basic_publish`), so guard the call to be tolerant in
                # unit tests and lightweight mocks.
                if hasattr(self.channel, "queue_declare"):
                    self.channel.queue_declare(queue=self.queue, durable=True)
                logging.info("MessageQueue: connected to RabbitMQ")
                return True, None
            except Exception as e:
                attempts += 1
                logging.warning(f"MessageQueue: connect attempt {attempts} failed: {e}")
                time.sleep(self.retry_delay)

        return False, f"Failed to connect after {self.max_retries} attempts"

    def publish(self, payload: dict, queue: Optional[str] = None) -> Tuple[bool, Optional[str]]:
        """Publish a JSON-serializable payload to the configured queue.

        If `queue` is provided it overrides the instance's default queue.
        Returns (success, error_message).
        """
        queue_name = queue or self.queue

        if not self.channel:
            ok, err = self.connect()
            if not ok:
                return False, err

        try:
            body = json.dumps(payload, default=str)
            self.channel.basic_publish(
                exchange='',
                routing_key=queue_name,
                body=body,
                properties=pika.BasicProperties(delivery_mode=2),
            )
            logging.info(f"MessageQueue: published payload to {queue_name}")
            return True, None
        except Exception as e:
            logging.error(f"MessageQueue: publish error: {e}")
            return False, str(e)

    def close(self) -> None:
        try:
            if self.connection and not self.connection.is_closed:
                self.connection.close()
                logging.info("MessageQueue: connection closed")
        except Exception:
            pass
