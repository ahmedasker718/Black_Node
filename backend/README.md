# BlackNode Backend — Quick Run Guide

This file contains minimal steps to run the backend locally (development container) and test endpoints.

Prerequisites

- Python 3.10
- `venv` support (installed in the dev container)
- RabbitMQ (optional for message-queue features)

Set up the virtual environment and install dependencies (from workspace root):

```bash
cd /workspaces/BlackNode/backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Start RabbitMQ (optional, for queueing):

```bash
# On Ubuntu systems in this environment
## Run with Docker Compose

# Optional: enable management UI
# sudo rabbitmq-plugins enable rabbitmq_management
# Visit http://localhost:15672 (default guest/guest)
```

Start the API server (from workspace root so `backend` package is importable):

```bash
cd /workspaces/BlackNode
./backend/.venv/bin/python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000 --log-level info
```

## Observability & Tracing

- جميع الوكلاء يمكنهم إرسال اللوجات والتتبع إلى OpenTelemetry Collector (otel-collector) عبر بروتوكول OTLP.
- يتم تصدير اللوجات إلى Loki ويمكن مراقبتها عبر Grafana (افتح <http://localhost:3000>).
- ملف الإعداد موجود في otel-collector-config.yaml ويدعم ربط أي خدمة Python أو Node.js عبر مكتبات OpenTelemetry الرسمية.

### مثال (Python)

```python
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)
span_processor = BatchSpanProcessor(OTLPSpanExporter(endpoint="localhost:4317", insecure=True))
trace.get_tracer_provider().add_span_processor(span_processor)
```

### مثال (Node.js)

```js
const { NodeTracerProvider } = require('@opentelemetry/sdk-trace-node');
const { OTLPTraceExporter } = require('@opentelemetry/exporter-trace-otlp-grpc');
const provider = new NodeTracerProvider();
const exporter = new OTLPTraceExporter({ url: 'http://localhost:4317' });
provider.addSpanProcessor(new BatchSpanProcessor(exporter));
provider.register();
```

---

## API Key Usage

All endpoints require an API key header:

```
X-API-Key: <your-key>  # Set via BACKEND_API_KEY env var (see .env or Docker Compose)
```

## Test endpoints (curl examples)

```bash
# Health
curl -H "X-API-Key: <your-key>" http://127.0.0.1:8000/

# Execute (POST)
curl -H "X-API-Key: <your-key>" -H "Content-Type: application/json" -d '{"task_name":"example","details":{"action":"analyze","path":"/workspaces/BlackNode"}}' http://127.0.0.1:8000/execute
```

## Postman & newman

- Import `postman/BlackNode.postman_collection.json` into Postman and run the sample requests.
- Or run the collection in CI/local with [newman](https://www.npmjs.com/package/newman):

 ```bash
 npx newman run postman/BlackNode.postman_collection.json --env-var "host=localhost" --env-var "port=8000" --env-var "api_key=<your-key>"
 ```

## Message Queue & Consumer

- The backend uses RabbitMQ for agent orchestration. If RabbitMQ is not running, the API will log publish errors but still accept tasks.
- To inspect the queue, visit [RabbitMQ UI](http://localhost:15672) (default guest/guest).
- To run the consumer manually:

 ```bash
 cd /workspaces/BlackNode/backend
 .venv/bin/python rabbitmq_consumer.py
 ```

- The consumer will dispatch tasks to the correct agent based on the message envelope.

## VS Code Extension

- The `blacknode-helper` VS Code extension is scaffolded under `backend/blacknode-helper/`.

Run with Docker Compose
-----------------------

To run the backend together with RabbitMQ and other infra using Docker Compose:

```bash
# from repository root
docker-compose up --build
```

This will build the backend image (using `backend/Dockerfile`) and start services:

- `rabbitmq` (AMQP + management UI on :15672)
- `postgres`, `neo4j`, `redis` (per the compose file)
- `backend` (FastAPI on :8000)

To stop and remove containers:

```bash
docker-compose down
```

## Troubleshooting

- **RabbitMQ UI:** <http://localhost:15672> (user/password)
- **Check queue messages:** Use RabbitMQ UI or `rabbitmqadmin` CLI.
- **Run consumer manually:** `make consumer` or see above.
- **API key required:** All endpoints require `X-API-Key` header (see `BACKEND_API_KEY` env var).
- **Common errors:**
  - "Connection refused" → Check RabbitMQ is running.
  - "401 Unauthorized" → Check API key header.
  - "Module not found" → Ensure venv is activated and dependencies installed.

## Quicklinks

- **Start dev environment:** `make dev` or `./scripts/dev.sh`
- **Run all tests:** `make test`
- **Run e2e tests:** `make e2e`
- **Run Postman collection:** `make postman`
- **Start consumer:** `make consumer`

---

## Model Training Pipeline (DVC/MLflow)

BlackNode supports automated data collection and model training using DVC and MLflow.

### Quick Start

1. Install DVC and MLflow dependencies:

   ```bash
   pip install -r ../requirements-dvc.txt
   ```

2. Run the DVC pipeline:

   ```bash
   dvc repro
   ```

   This will:
   - Export collected agent data (from CapacitorAgent)
   - Validate and clean the data
   - Train a (dummy) model
   - Validate the model and output a report

3. All pipeline steps and outputs are tracked in `dvc.yaml`, `data/`, `models/`, and `reports/`.

4. You can extend the scripts in `scripts/` to implement real model training and validation logic.

### Notes

- The pipeline is modular and can be scheduled or triggered by data thresholds.
- All data is anonymized by the CapacitorAgent before export.
- MLflow can be used to track experiments and model versions.
- See `dvc.yaml` and `scripts/` for details.

---

For more, see `CONTRIBUTING.md` and the master plan.
