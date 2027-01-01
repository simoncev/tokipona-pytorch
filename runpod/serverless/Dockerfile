FROM ollama/ollama:0.40.26
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv ca-certificates \
    && python3 -m venv /opt/worker && /opt/worker/bin/pip install --no-cache-dir runpod==1.7.13 \
    && rm -rf /var/lib/apt/lists/*
ENV OLLAMA_MODELS=/opt/models OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 OLLAMA_NUM_PARALLEL=1
COPY models/ /opt/models/
COPY worker.py /opt/worker.py
ENTRYPOINT ["/opt/worker/bin/python", "-u", "/opt/worker.py"]
CMD []

