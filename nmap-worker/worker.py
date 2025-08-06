import subprocess
import json
import os
import time
from kafka import KafkaConsumer, KafkaProducer
from kafka.errors import NoBrokersAvailable

# --- Get configuration from environment variables ---
KAFKA_BROKER = os.environ.get('KAFKA_BROKER')
INPUT_TOPIC = os.environ.get('INPUT_TOPIC')
OUTPUT_TOPIC = os.environ.get('OUTPUT_TOPIC')
WORKER_GROUP_ID = os.environ.get('WORKER_GROUP_ID')

def get_kafka_consumer():
    """Tries to connect to Kafka, retrying if it's not available."""
    while True:
        try:
            consumer = KafkaConsumer(
                INPUT_TOPIC,
                bootstrap_servers=KAFKA_BROKER,
                group_id=WORKER_GROUP_ID,
                auto_offset_reset='earliest', # Start reading at the beginning of the topic
                consumer_timeout_ms=float('inf') # Wait indefinitely for messages
            )
            print(f"[{WORKER_GROUP_ID}] Successfully connected to Kafka and subscribed to topic '{INPUT_TOPIC}'.")
            return consumer
        except NoBrokersAvailable:
            print(f"[{WORKER_GROUP_ID}] Kafka broker not available. Retrying in 5 seconds...")
            time.sleep(5)

def main():
    print(f"Starting {WORKER_GROUP_ID}...")
    
    consumer = get_kafka_consumer()
    
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )

    for message in consumer:
        try:
            target = message.value.decode('utf-8')
            print(f"[{WORKER_GROUP_ID}] Received target: {target}")

            # #############################################################
            # ##  CUSTOM TOOL LOGIC GOES HERE                            ##
            # #############################################################

            # Example for Subfinder
            if WORKER_GROUP_ID == 'subfinder-group':
                command = ['subfinder', '-d', target, '-silent']
                process = subprocess.run(command, capture_output=True, text=True)
                for subdomain in process.stdout.strip().split('\n'):
                    if subdomain:
                        producer.send(OUTPUT_TOPIC, value=subdomain.encode('utf-8'))

            # Example for Nmap
            elif WORKER_GROUP_ID == 'nmap-group':
                command = ['nmap', '-sV', '--open', '-T4', '-p', '80,443', target]
                process = subprocess.run(command, capture_output=True, text=True)
                if '80/tcp open' in process.stdout:
                    producer.send(OUTPUT_TOPIC, value=f'http://{target}'.encode('utf-8'))
                if '443/tcp open' in process.stdout:
                    producer.send(OUTPUT_TOPIC, value=f'https://{target}'.encode('utf-8'))

            # Example for Nuclei
            elif WORKER_GROUP_ID == 'nuclei-group':
                command = ['nuclei', '-u', target, '-json', '-silent']
                process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
                for line in process.stdout:
                    if line.strip():
                        producer.send(OUTPUT_TOPIC, value=line.strip().encode('utf-8'))

            # Example for Dirsearch
            elif WORKER_GROUP_ID == 'dirsearch-group':
                command = ['python3', '/opt/dirsearch/dirsearch.py', '-u', target, '--json-report=/tmp/dirsearch.json', '-q']
                subprocess.run(command)
                try:
                    with open('/tmp/dirsearch.json', 'r') as f:
                        producer.send(OUTPUT_TOPIC, value=f.read().encode('utf-8'))
                except FileNotFoundError:
                    pass

            producer.flush()
            print(f"[{WORKER_GROUP_ID}] Finished processing: {target}")

        except Exception as e:
            print(f"[{WORKER_GROUP_ID}] An error occurred: {e}")


if __name__ == "__main__":
    main()