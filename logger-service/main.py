"""
Logger Service - Queue Consumer
This service consumes messages from RabbitMQ queue and writes them to a log file
"""
import os
import pika
import json
import time
from datetime import datetime

# RabbitMQ Configuration
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest")
QUEUE_NAME = "logs_queue"
LOG_FILE = "application.log"


def setup_log_file():
    """Create log file if it doesn't exist"""
    log_dir = os.path.dirname(os.path.abspath(LOG_FILE))
    os.makedirs(log_dir, exist_ok=True)
    
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            f.write(f"=== Log File Created at {datetime.now().isoformat()} ===\n\n")
    
    print(f"✓ Log file: {os.path.abspath(LOG_FILE)}")


def write_log(log_data):
    """Write log data to file"""
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_line = f"[{timestamp}] [{log_data.get('level', 'INFO')}] {log_data.get('message', 'No message')}\n"
            f.write(log_line)
            
            # Write additional metadata
            if 'timestamp' in log_data:
                f.write(f"  Original Timestamp: {log_data['timestamp']}\n")
            if 'processed_at' in log_data:
                f.write(f"  Processed At: {log_data['processed_at']}\n")
            f.write("\n")
            
        print(f"✓ Logged: {log_data.get('message', 'No message')}")
    except Exception as e:
        print(f"✗ Error writing to log file: {e}")


def callback(ch, method, properties, body):
    """
    Callback function for processing queue messages
    """
    try:
        # Parse message
        log_data = json.loads(body)
        print(f"\n📩 Received message from queue:")
        print(f"   {json.dumps(log_data, indent=2)}")
        
        # Write to log file
        write_log(log_data)
        
        # Acknowledge message
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except json.JSONDecodeError as e:
        print(f"✗ Error decoding JSON: {e}")
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"✗ Error processing message: {e}")
        ch.basic_ack(delivery_tag=method.delivery_tag)


def connect_with_retry(max_retries=10, retry_delay=5):
    """
    Connect to RabbitMQ with retry logic
    """
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300
    )
    
    for attempt in range(max_retries):
        try:
            connection = pika.BlockingConnection(parameters)
            print(f"✓ Connected to RabbitMQ at {RABBITMQ_HOST}:{RABBITMQ_PORT}")
            return connection
        except Exception as e:
            print(f"✗ Connection attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                print(f"  Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                raise


def main():
    """
    Main function to start the logger service
    """
    print("🚀 Logger Service Starting...")
    print(f"   RabbitMQ: {RABBITMQ_HOST}:{RABBITMQ_PORT}")
    print(f"   Queue: {QUEUE_NAME}")
    
    # Setup log file
    setup_log_file()
    
    # Connect to RabbitMQ
    connection = connect_with_retry()
    channel = connection.channel()
    
    # Declare queue (in case it doesn't exist)
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    
    # Set QoS - process one message at a time
    channel.basic_qos(prefetch_count=1)
    
    # Start consuming
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
    
    print(f"\n✓ Logger Service is running!")
    print(f"  Waiting for messages from '{QUEUE_NAME}' queue...")
    print(f"  Press Ctrl+C to exit\n")
    
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print("\n⚠ Shutting down...")
        channel.stop_consuming()
        connection.close()
        print("✓ Logger Service stopped")


if __name__ == "__main__":
    main()
