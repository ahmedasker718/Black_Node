# Contributing to BlackNode

Thank you for your interest in contributing!

## How to Contribute

- Fork the repository and create a feature branch.
- Make your changes with clear, descriptive commits.
- Add or update tests as needed.
- Run all tests locally (`make test` and `make e2e`).
- Ensure the Postman collection passes (`make postman`).
- Open a pull request with a clear description of your changes and why they are needed.

## Developer Quicklinks

- **Start dev environment:** `make dev` or `./scripts/dev.sh`
- **Run all tests:** `make test`
- **Run e2e tests:** `make e2e`
- **Run Postman collection:** `make postman`
- **Start consumer:** `make consumer`

## Troubleshooting

- **RabbitMQ UI:** <http://localhost:15672> (user/password)
- **Check queue messages:** Use RabbitMQ UI or `rabbitmqadmin` CLI.
- **Run consumer manually:** `make consumer`
- **API key required:** All endpoints require `X-API-Key` header (see `BACKEND_API_KEY` env var).

## Code Style

- Follow PEP8 for Python code.
- Use clear docstrings and comments.

## Reporting Issues

- Use GitHub Issues for bugs, feature requests, and questions.

---

Happy hacking!
