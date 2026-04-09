#!/bin/bash
<<<<<<< HEAD
# setup.sh - Helper script to initialize the project

set -e

echo "Setting up Aletheia environment..."

# 1. Create Virtual Environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Created virtual environment 'venv'."
fi

# 2. Activate and Install Dependencies
source venv/bin/activate
echo "Installing dependencies..."
pip install -r requirements.txt

# 3. Running instructions
echo "--------------------------------------------------------"
echo "Setup Complete!"
echo "To run the backend (FastAPI):"
echo "  source venv/bin/activate && uvicorn api.main:app --reload"
echo ""
echo "To run the frontend (Streamlit):"
echo "  source venv/bin/activate && streamlit run ui/app.py"
echo ""
echo "Do not forget to set up your Supabase database schema matching"
echo "the specs before running the system!"
echo "--------------------------------------------------------"
=======

# Multi-Agent AI Research System Setup Script

echo "Creating Python virtual environment..."
python -m venv venv

echo "Activating virtual environment..."
# Compatibility for Git Bash / Windows vs Unix
if [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo "Installing requirements..."
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f ".env" ]; then
    echo "Copying .env.example to .env..."
    cp .env.example .env
    echo "IMPORTANT: Please open .env and add your GROQ_API_KEY before running searches."
else
    echo ".env file already exists."
fi

echo "Running Streamlit Application..."
streamlit run ui/app.py
>>>>>>> 0fb448ea (Research Agent)
