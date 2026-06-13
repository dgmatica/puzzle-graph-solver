FROM python:3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY main.py .
COPY number_generator.py .
COPY simple_dfs.py .
COPY beam_search.py .
COPY sota_algorithm.py .
COPY numbers.txt .

CMD ["python", "main.py"]
