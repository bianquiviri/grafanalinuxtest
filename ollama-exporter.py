#!/usr/bin/env python3
from prometheus_client import start_http_server, Gauge
import requests
import time
import os

REQUESTS_TOTAL = Gauge('ollama_requests_total', 'Total requests to Ollama')
ACTIVE_REQUESTS = Gauge('ollama_active_requests', 'Active requests')
LOADED_MODELS = Gauge('ollama_loaded_models', 'Loaded models count')
MODEL_COUNT = Gauge('ollama_model_count', 'Total models available')

OLLAMA_HOST = os.environ.get('OLLAMA_HOST', 'http://host.docker.internal:11434')

def collect():
    try:
        resp = requests.get(f'{OLLAMA_HOST}/api/tags', timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            models = data.get('models', [])
            MODEL_COUNT.set(len(models))
            for _ in models:
                REQUESTS_TOTAL.inc()
    except Exception as e:
        pass

    try:
        resp = requests.get(f'{OLLAMA_HOST}/api/ps', timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            ACTIVE_REQUESTS.set(len(data.get('models', [])))
    except Exception as e:
        pass

start_http_server(9101)
print('Ollama exporter started on port 9101')
while True:
    collect()
    time.sleep(10)