"""
API 1 - FastAPI Service
This service exposes an HTTP endpoint and acts as a gRPC client to API 2
"""
import sys
import os
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import grpc

# Add grpc-proto to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc-proto'))
import logger_pb2
import logger_pb2_grpc

app = FastAPI(title="API 1 - gRPC Client")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# gRPC Configuration
GRPC_HOST = os.getenv("GRPC_HOST", "localhost")
GRPC_PORT = os.getenv("GRPC_PORT", "50051")


@app.get("/")
async def root():
    return {"message": "API 1 - gRPC Client Service", "status": "running"}


@app.post("/trigger")
async def trigger_log():
    """
    Endpoint that triggers a gRPC call to API 2
    """
    try:
        # Create gRPC channel
        channel = grpc.insecure_channel(f'{GRPC_HOST}:{GRPC_PORT}')
        stub = logger_pb2_grpc.LoggerServiceStub(channel)
        
        # Prepare log message
        timestamp = datetime.now().isoformat()
        log_message = f"Log triggered from API 1 at {timestamp}"
        
        # Create request
        request = logger_pb2.LogRequest(
            message=log_message,
            level="INFO",
            timestamp=timestamp
        )
        
        # Make gRPC call to API 2
        print(f"Sending gRPC request to {GRPC_HOST}:{GRPC_PORT}")
        response = stub.LogMessage(request)
        
        channel.close()
        
        return {
            "status": "success",
            "message": "Log sent via gRPC",
            "grpc_response": {
                "success": response.success,
                "message": response.response_message
            },
            "timestamp": timestamp
        }
    except Exception as e:
        print(f"Error calling gRPC service: {e}")
        return {
            "status": "error",
            "message": f"Failed to send log via gRPC: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8001"))
    print(f"Starting API 1 on port {port}...")
    print(f"gRPC target: {GRPC_HOST}:{GRPC_PORT}")
    uvicorn.run(app, host="0.0.0.0", port=port)
