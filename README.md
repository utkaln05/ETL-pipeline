# ETL Pipeline (Airflow)

A compact Apache Airflow ETL project that demonstrates extracting current weather data from Open-Meteo and storing it into a Postgres metadata/analytics table. This README is tailored for GitHub and includes setup, run, and troubleshooting instructions for local Docker-based development.

---

## Repo layout

- `dags/`
  - `etlweather.py` — TaskFlow DAG that extracts, transforms, and loads current weather to Postgres.
  - `exampledag.py` — Example DAG (kept for reference).
- `Dockerfile` — Custom Airflow runtime image (based on an Astro runtime image) extended with project `requirements.txt`.
- `docker-compose.yml` — Compose file to run Postgres for local development.
- `requirements.txt` — Python packages required by the runtime image (Airflow providers, DB drivers).
- `airflow_settings.yaml` — Local-only Airflow settings for connections, variables, and pools.
- `packages.txt` — OS-level packages for the image (if needed).
- `README.md` — This file.

---

## High-level architecture

This project follows a simple ETL pattern using Airflow's TaskFlow API:

- extract: HTTP call to Open-Meteo to get `current_weather` for a configured latitude/longitude
- transform: select relevant fields and parse the returned timestamp into a Python `datetime`
- load: insert a row into a Postgres table `weather` (table is created if not present)

The DAG uses Airflow provider hooks (`HttpHook` and `PostgresHook`) which require the corresponding `apache-airflow-providers-*` packages to be installed in the running Airflow environment.

---

## Prerequisites

- Docker Desktop (Windows) or Docker Engine
- Docker Compose v2 (the `docker compose` CLI)
- (Recommended on Windows) WSL2 for smoother Linux behavior

---

## Local development guide (quick)

1) Build and start Postgres (from project root):

```powershell
docker compose up -d --build
```

2) Verify the Postgres container is running:

```powershell
docker compose ps
```

3) Connect to the DB (example connection values):

- Host: `localhost`
- Port: `5433` (this repo maps host 5433 to container 5432 to avoid common local conflicts)
- User: `postgres`
- Password: `postgres`
- DB: `postgres`

4) Airflow image & providers

If you run Airflow in Docker, make sure the image includes provider packages. The repo's `Dockerfile` is set to copy `requirements.txt` and run pip install. After editing `requirements.txt`, rebuild and restart the stack:

```powershell
docker compose build --no-cache
docker compose up -d
```

5) Initialize Airflow metadata DB (once Postgres is up). Run this in the Airflow service/container context:

```powershell
# If an `airflow` service exists in compose:
docker compose run --rm airflow airflow db upgrade

# Or, execute inside the running container:
docker exec -it <airflow_container> bash -lc "airflow db upgrade"
```

Create an admin user:

```powershell
docker compose run --rm airflow airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@example.com
```

Open the Airflow UI at `http://localhost:8080`.

---

## Common issues and fixes

- ModuleNotFoundError: `airflow.providers.*`
  - The running Airflow environment must have provider packages installed. Add them to `requirements.txt` and rebuild the image used by your Airflow service, or install them temporarily inside the running container with `pip install apache-airflow-providers-http apache-airflow-providers-postgres`.

- Port allocation errors (e.g., `Bind for 0.0.0.0:5432 failed`)
  - If host 5432 is in use (e.g., local Postgres), either free that port or map a different host port. Current repo uses `5433:5432` to reduce conflicts.

- `airflow db init` failing during Docker image build
  - Do not run DB initialization at build time. The metadata DB must be accessible (Postgres running) when migrations run. Initialize DB during container startup or via a short-lived `airflow-init` service that depends on `postgres`.

- Editor/linter shows unresolved `airflow` imports
  - Install Airflow providers in your local Python environment (used by the editor), or configure the editor to use a virtualenv/WSL environment that has Airflow installed.

---

## Example: query inserted weather rows

```python
import psycopg2
conn = psycopg2.connect(host='localhost', port=5433, user='postgres', password='postgres', dbname='postgres')
cur = conn.cursor()
cur.execute('SELECT * FROM weather ORDER BY id DESC LIMIT 10')
print(cur.fetchall())
cur.close()
conn.close()
```

---

## How to contribute

- Open issues for bugs and feature requests.
- Send pull requests for changes. Keep PRs small and describe the intent, what changed and why.

---

## License

Add a license file to this repo if you plan to publish. Common choices: MIT, Apache-2.0.

---

If you want, I can also:
- Add an `airflow` service and an `airflow-init` service to `docker-compose.yml` (so the full stack runs from compose).
- Add `CONTRIBUTING.md` and a `LICENSE` file (MIT) and commit them.

Tell me which additions you'd like and I will implement them.
