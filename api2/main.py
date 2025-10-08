"""
API 2 - gRPC Server + Queue Publisher
This service implements gRPC server and publishes logs to RabbitMQ queue
"""
import sys
import os
from concurrent import futures
import grpc
import pika
import json
from datetime import datetime

# Add grpc-proto to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc-proto'))
import logger_pb2
import logger_pb2_grpc


# RabbitMQ Configuration
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest")
QUEUE_NAME = "logs_queue"


class LoggerServicer(logger_pb2_grpc.LoggerServiceServicer):
    """
    gRPC Server implementation
    """
    def __init__(self):
        self.connection = None
        self.channel = None
        self.setup_rabbitmq()
    
    def setup_rabbitmq(self):
        """Setup RabbitMQ connection and channel"""
        try:
            credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
            parameters = pika.ConnectionParameters(
                host=RABBITMQ_HOST,
                port=RABBITMQ_PORT,
                credentials=credentials,
                heartbeat=600,
                blocked_connection_timeout=300
            )
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare queue
            self.channel.queue_declare(queue=QUEUE_NAME, durable=True)
            print(f"✓ Connected to RabbitMQ at {RABBITMQ_HOST}:{RABBITMQ_PORT}")
            print(f"✓ Queue '{QUEUE_NAME}' is ready")
        except Exception as e:
            print(f"✗ Error connecting to RabbitMQ: {e}")
            print("  Service will continue but messages won't be queued")
    
    def LogMessage(self, request, context):
        """
        Handle incoming gRPC LogMessage requests
        """
        print(f"\n📨 Received gRPC request:")
        print(f"   Message: {request.message}")
        print(f"   Level: {request.level}")
        print(f"   Timestamp: {request.timestamp}")
        
        try:
            # Prepare log data for queue
            log_data = {
                "message": request.message,
                "level": request.level,
                "timestamp": request.timestamp,
                "processed_at": datetime.now().isoformat()
            }
            
            # Publish to RabbitMQ
            if self.channel and self.connection and not self.connection.is_closed:
                self.channel.basic_publish(
                    exchange='',
                    routing_key=QUEUE_NAME,
                    body=json.dumps(log_data),
                    properties=pika.BasicProperties(
                        delivery_mode=2,  # make message persistent
                    )
                )
                print(f"✓ Published log to queue: {QUEUE_NAME}")
                
                return logger_pb2.LogResponse(
                    success=True,
                    response_message="Log successfully queued"
                )
            else:
                print("✗ RabbitMQ connection not available")
                return logger_pb2.LogResponse(
                    success=False,
                    response_message="Queue connection not available"
                )
                
        except Exception as e:
            print(f"✗ Error publishing to queue: {e}")
            return logger_pb2.LogResponse(
                success=False,
                response_message=f"Error: {str(e)}"
            )
    
    def close(self):
        """Close RabbitMQ connection"""
        if self.connection and not self.connection.is_closed:
            self.connection.close()
            print("✓ RabbitMQ connection closed")


def serve():
    """
    Start gRPC server
    """
    port = os.getenv("GRPC_PORT", "50051")
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    servicer = LoggerServicer()
    logger_pb2_grpc.add_LoggerServiceServicer_to_server(servicer, server)
    
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    
    print(f"🚀 API 2 - gRPC Server started on port {port}")
    print(f"   Listening for gRPC connections...")
    print(f"   Connected to RabbitMQ: {RABBITMQ_HOST}:{RABBITMQ_PORT}")
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\n⚠ Shutting down...")
        servicer.close()
        server.stop(0)


if __name__ == "__main__":
    serve()
