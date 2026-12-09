FROM python:3.13-slim

WORKDIR /app

COPY log_output/app.py .
COPY log_serverless/server.py .

ENV PYTHONUNBUFFERED=1

CMD ["python", "-u", "app.py"]