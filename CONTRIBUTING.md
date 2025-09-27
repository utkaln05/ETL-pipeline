# Contributing

Thanks for your interest in contributing to this ETL pipeline project. Contributions are welcome — small fixes, documentation improvements, and bug reports are all helpful.

How to contribute

- Fork the repository and create a feature branch for your changes (use a descriptive branch name).
- Write clear, focused commits. Keep PRs small and focused on a single change where possible.
- Open a pull request and describe what you changed and why. Include steps to reproduce or test your change.
- If your change requires new dependencies or environment changes, update `requirements.txt` and `README.md`.

Development workflow

- Run `docker compose up -d --build` to start Postgres and (optionally) Airflow (see `docker-compose.yml`).
- Use the `airflow-init` service to initialize the Airflow DB once Postgres is available:

```powershell
docker compose run --rm airflow-init
```

- Run tests or scripts locally where appropriate.

Reporting bugs

- Open an issue with a clear title and reproducible steps. Attach logs and error messages when relevant.

Code style

- Keep code simple and readable. Follow PEP8 for Python code and include type hints where they help clarity.

Thanks — we appreciate contributions of all sizes!
