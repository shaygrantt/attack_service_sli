# Use a Python base image
FROM python:3.9-slim

# Install git and clone dirsearch
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*
RUN git clone https://github.com/maurosoria/dirsearch.git /opt/dirsearch

# Install dirsearch and our kafka requirements
COPY requirements.txt .
RUN pip install -r /opt/dirsearch/requirements.txt
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

# Copy worker script
WORKDIR /app
COPY ./dirsearch-worker/worker.py .

CMD ["python", "worker.py"]