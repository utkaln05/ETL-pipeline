FROM astrocrpublic.azurecr.io/runtime:3.0-12

# NOTE: Do not run `airflow db init` during image build. Database initialization
# requires a running metadata database (Postgres) and runtime configuration.
# Initialize the Airflow DB at container start or via a one-off command after
# bringing up Postgres (see README / instructions).

# Install additional Python requirements (provider packages) into the runtime image
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt || true