#!/bin/bash

# Configuration
BACKEND_DIR="backend"
FRONTEND_DIR="frontend"
BACKEND_PORT=8000
FRONTEND_PORT=5173

# Function to handle cleanup
cleanup() {
    echo -e "\n\033[1;31mShutting down all services...\033[0m"
    # Kill the entire process group of this script to ensure children like vite/uvicorn workers die
    # Using negative PID (-$$) targets the entire process group
    kill -TERM -$$ 2>/dev/null
    exit 0
}

# Trap signals (SIGINT for Ctrl+C, SIGTERM for kill, EXIT for script end)
trap cleanup SIGINT SIGTERM EXIT

echo -e "\033[1;34mStarting Trading Agent System...\033[0m"

# 1. Start Backend
echo -e "\033[1;32m[Backend]\033[0m Activating venv and starting server on port $BACKEND_PORT..."
if [ ! -d "$BACKEND_DIR/venv" ]; then
    echo -e "\033[1;31mError: Backend virtual environment not found in $BACKEND_DIR/venv\033[0m"
    echo -e "Please create it using: python -m venv $BACKEND_DIR/venv"
    exit 1
fi

export PORT=$BACKEND_PORT
cd "$BACKEND_DIR"
source venv/bin/activate
# Bind to 0.0.0.0 to avoid localhost/127.0.0.1 ambiguity on Mac
uvicorn main:app --host 0.0.0.0 --port $BACKEND_PORT --reload &
cd ..

# 2. Start Frontend
echo -e "\033[1;32m[Frontend]\033[0m Starting dev server on port $FRONTEND_PORT..."
if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
    echo -e "\033[1;33mWarning: node_modules not found. Attempting npm install...\033[0m"
    cd "$FRONTEND_DIR" && npm install && cd ..
fi

cd "$FRONTEND_DIR"
npm run dev -- --port $FRONTEND_PORT &
cd ..

echo -e "\n\033[1;36mBoth services are starting up.\033[0m"
echo -e "Backend:  http://localhost:$BACKEND_PORT"
echo -e "Frontend: http://localhost:$FRONTEND_PORT"
echo -e "\nPress \033[1;33mCtrl+C\033[0m to stop everything."

# Wait for background processes
wait

