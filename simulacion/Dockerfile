FROM python:3.11-slim

WORKDIR /app

COPY simulacion/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY simulacion /app/simulacion

CMD ["python", "simulacion/simulador_nodos.py"]
