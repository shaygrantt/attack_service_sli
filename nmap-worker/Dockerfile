# Use a slim base image
FROM python:3.9-slim

# Install nmap
RUN apt-get update && apt-get install -y nmap && rm -rf /var/lib/apt/lists/*

# Install Kafka client
COPY requirements.txt .
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

# Copy worker script
WORKDIR /app
COPY ./nmap-worker/worker.py .

CMD ["python", "worker.py"]