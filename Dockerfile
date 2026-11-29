FROM python:3.12-slim
WORKDIR /app
ENV PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --disable-pip-version-check --no-cache-dir -r requirements.txt
COPY src ./src
COPY tests ./tests
COPY sample_data ./sample_data
COPY pyproject.toml ./
USER 10001
EXPOSE 8000
CMD ["uvicorn", "leasehub.api:app", "--host", "0.0.0.0", "--port", "8000"]
