FROM python:3.10-slim
WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY serving/main.py /app/main.py
COPY serving/jobs_provider.py /app/jobs_provider.py
COPY scripts /app/scripts
COPY artifacts /app/artifacts

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
