FROM python:3.10-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY run.py ./run.py

# директория под БД
RUN mkdir -p /app/data

CMD ["python", "run.py"]
