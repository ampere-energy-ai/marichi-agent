#!/usr/bin/env python3
"""
Start A2A Server for testing hybrid communication
Run this before starting the Streamlit app to test A2A protocol
"""
import uvicorn
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from src.a2a.server import a2a_server

def start_server():
    print("🚀 Starting A2A Server for Marichi Agent System")
    print("📡 Agent endpoints will be available at:")
    print("   - http://localhost:8000/a2a/marichi")
    print("   - http://localhost:8000/a2a/grant")
    print("   - http://localhost:8000/a2a/finance")
    print("🔍 Agent discovery: http://localhost:8000/a2a/agents")
    print("💚 Health check: http://localhost:8000/health")
    print("-" * 50)

    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not set - agents may not work properly")
        print("   Set your API key in .env file")
        print()

    uvicorn.run(
        a2a_server.app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

if __name__ == "__main__":
    start_server()