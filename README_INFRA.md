# BlackNode Infrastructure Setup

This guide explains how to start the required backend services for BlackNode using Docker Compose.

## Services

- **RabbitMQ**: Message queue for agent communication
- **Redis**: Caching and rate-limiting
- **Neo4j**: Project Graph storage
- **PostgreSQL**: User data, preferences, audit logs

## Quick Start

1. Ensure Docker and Docker Compose are installed.
2. In the project root, run:

   ```bash
   docker compose up -d
   ```

3. Access service dashboards:
   - RabbitMQ: <http://localhost:15672> (user/password)
   - Neo4j: <http://localhost:7474> (neo4j/password)
   - PostgreSQL: localhost:5432 (blacknode/blacknode)
   - Redis: localhost:6379

4. To stop all services:

   ```bash
   docker compose down
   ```

## Notes

- Data is persisted in Docker volumes (`neo4j_data`, `pg_data`).
- Change default passwords for production use.
- Each agent should connect to these services using the above credentials.

## Model Training Pipeline (DVC/MLflow)

BlackNode supports automated data collection and model training using DVC and MLflow.

### Quick Start

1. Install DVC and MLflow dependencies:

   ```bash
   pip install -r requirements-dvc.txt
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
