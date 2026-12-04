FROM python:3.12.8-slim-bookworm
WORKDIR /project
ENV PYTHONPATH=/project
COPY requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
COPY . .
RUN useradd --create-home worker && chown -R worker:worker /project
USER worker
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
