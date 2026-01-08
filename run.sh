#!/bin/bash

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed."
    exit 1
fi

# Install dependencies if not present
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Starting Local AI Gateway..."
echo "Dashboard available at: http://localhost:8000"
echo "API Endpoint: http://localhost:8000/v1/chat/completions"

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
