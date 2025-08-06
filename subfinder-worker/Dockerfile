# Use the official subfinder image
FROM projectdiscovery/subfinder:v2.6.5

# Install Python and Kafka client
RUN apk add --no-cache python3 py3-pip
COPY requirements.txt .
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

# Copy worker script
WORKDIR /app
COPY ./subfinder-worker/worker.py .

CMD ["python3", "worker.py"]