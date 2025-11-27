#!/bin/bash

echo "Starting AI Cybersecurity Agent System..."

# Start the backend API server in the background
echo "Starting backend API server..."
cd /workspace/ai-cybersecurity-agent
uvicorn backend.api:app --host 0.0.0.0 --port 8000 &

# Wait a moment for the backend to start
sleep 3

# Start the frontend development server in the background
echo "Starting frontend development server..."
cd /workspace/ai-cybersecurity-agent/frontend
npm install
npm run dev &

# Wait for both servers to be ready
echo "Waiting for servers to be ready..."
sleep 5

echo "AI Cybersecurity Agent System is running!"
echo "Backend API: http://localhost:8000"
echo "Frontend UI: http://localhost:3000"
echo "Press Ctrl+C to stop the system"

# Keep the script running
wait