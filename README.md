# demo-bank-reconciliation-analytics-service (Python / FastAPI)

A deliberately **complex** Python microservice to stress-test SenfoAI with:
- FastAPI REST APIs with routers + dependency injection
- MongoDB (Motor async) persistence
- Redis cache + distributed lock
- Kafka (aiokafka) consumers/producers
- Cross-service REST calls (httpx) to demo-bank Spring Boot services
- Background scheduler + reconciliation jobs
- Prometheus metrics + structured logging
- Layered architecture (api -> services -> repositories -> models)

## APIs
- `POST /recon/run` : trigger reconciliation run (sync)
- `POST /recon/run-async` : trigger async run (background task)
- `GET /recon/runs` : list recent runs
- `GET /recon/runs/{run_id}` : get run details
- `GET /recon/discrepancies` : query discrepancies
- `POST /recon/discrepancies/{id}/resolve` : resolve a discrepancy
- `GET /health` : health
- `GET /metrics` : Prometheus metrics

## Kafka
- Consumes: `demo-bank.ledger.events`, `demo-bank.payments.events`
- Produces: `demo-bank.reporting.events` (recon summary)

## Run locally
1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. `cp .env.example .env` and adjust
4. `uvicorn app.main:app --reload --port 8096`

## Notes
This is a demo repo for call graphs & flow diagrams, not production-grade reconciliation.
