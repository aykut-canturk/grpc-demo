FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto files and generate gRPC code
COPY ../grpc-proto/logger.proto /app/grpc-proto/
WORKDIR /app/grpc-proto
RUN python -m grpc_tools.protoc \
    --proto_path=. \
    --python_out=. \
    --grpc_python_out=. \
    logger.proto

# Copy application code
WORKDIR /app
COPY main.py .

# Expose gRPC port
EXPOSE 50051

# Run the application
CMD ["python", "main.py"]
