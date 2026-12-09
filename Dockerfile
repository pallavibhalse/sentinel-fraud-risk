FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends nginx gettext-base \
    && rm -rf /var/lib/apt/lists/*
COPY pyproject.toml README.md ./
COPY fraud_risk ./fraud_risk
COPY dashboard ./dashboard
COPY nginx.conf.template start.sh ./
COPY .streamlit ./.streamlit
RUN pip install --no-cache-dir .
RUN python -m fraud_risk.train --output models
ENV FRAUD_MODEL_PATH=/app/models/model.joblib FRAUD_DB_PATH=/app/data/transactions.db
EXPOSE 8000 8501 10000
CMD ["bash", "start.sh"]
