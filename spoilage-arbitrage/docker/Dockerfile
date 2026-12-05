
FROM apache/superset:latest

USER root

RUN /usr/local/bin/pip --python /app/.venv install --no-cache-dir snowflake-sqlalchemy

USER superset
