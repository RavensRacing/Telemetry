import requests
import json
from kafka import KafkaProducer

# Kafka configuration
KAFKA_BROKER = "localhost:9092"  # Change this to your Kafka broker address
KAFKA_TOPIC = "telemetry-data"

# Create Kafka producer
producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),  # Convert data to JSON
    key_serializer=lambda k: k.encode("utf-8") if k else None,  # Serialize key
)

def send_to_kafka(data):
    """Send each item in data to Kafka topic."""
    for item in data:
        key = str(item.get("id", ""))  # Use "id" as the key if available
        producer.send(KAFKA_TOPIC, key=key, value=item)
    producer.flush()  # Ensure all messages are sent

# Fetch data from REST API
url = "http://127.0.0.1:8000/telemetry/"
response = requests.get(url)

if response.status_code == 200:
    data = response.json()  # Convert response to JSON
    send_to_kafka(data)  # Send data to Kafka
    print("Data successfully sent to Kafka.")
else:
    print(f"Failed to retrieve data. Status code: {response.status_code}")
