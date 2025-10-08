"""
Script to generate Python code from proto files
Run this script to generate gRPC stubs
"""
import os
import subprocess

proto_file = "logger.proto"
output_dir = "."

# Generate Python gRPC code
command = [
    "python", "-m", "grpc_tools.protoc",
    f"--proto_path={output_dir}",
    f"--python_out={output_dir}",
    f"--grpc_python_out={output_dir}",
    proto_file
]

print("Generating gRPC code from proto files...")
print(f"Command: {' '.join(command)}")

try:
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    print("✓ Successfully generated gRPC code!")
    print(f"  - {proto_file.replace('.proto', '_pb2.py')}")
    print(f"  - {proto_file.replace('.proto', '_pb2_grpc.py')}")
except subprocess.CalledProcessError as e:
    print(f"✗ Error generating gRPC code: {e}")
    print(f"stdout: {e.stdout}")
    print(f"stderr: {e.stderr}")
