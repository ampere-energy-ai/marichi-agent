#!/usr/bin/env python3
"""
Simple test script that loads .env manually and tests MCP protocol
"""
import asyncio
import os

# Manual .env loading
def load_env_file():
    env_path = '.env'
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.strip() and not line.startswith('#') and '=' in line:
                    key, value = line.strip().split('=', 1)
                    os.environ[key] = value
        print("✅ Loaded .env file")
    else:
        print("⚠️  No .env file found")

# Load environment
load_env_file()

from src.models.client import ClientProfile
from src.orchestration.workflow import AgentOrchestrator
from src.orchestration.hybrid_hub import CommunicationProtocol

async def test_mcp_protocol():
    print("🧪 SIMPLE MCP PROTOCOL TEST")
    print("=" * 35)

    # Check API key
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key:
        print(f"✅ OpenAI API Key loaded: {api_key[:20]}...")
    else:
        print("❌ No OpenAI API key found in environment")
        return

    # Sample client
    client = ClientProfile(
        business_name="DeLorean Wines",
        business_purpose="we design exotic wines using cutting-edge fermentation systems",
        client_name="Tara Smith",
        business_address="123 Maple St, Arlington VA 21215",
        zip_code="21215"
    )

    test_query = "I need help controlling costs during the recession."

    print(f"👤 Client: {client.client_name}")
    print(f"💬 Query: {test_query}")
    print()

    # Test MCP Protocol
    print("📡 TESTING MCP PROTOCOL")
    print("-" * 25)

    try:
        orchestrator = AgentOrchestrator(CommunicationProtocol.MCP)
        response = await orchestrator.process_client_request(test_query, client)

        print(f"✅ MCP Success!")
        print(f"   Protocol: {response.get('communication_protocol', 'unknown')}")
        print(f"   Routing: {response.get('routing_decisions', [])}")

        action_plan = response.get('action_plan', {})
        recommendations = action_plan.get('recommendations', [])
        print(f"   Recommendations: {len(recommendations)}")

        if recommendations:
            print("   📋 Action Plan:")
            for i, rec in enumerate(recommendations[:2], 1):  # Show first 2
                print(f"      {i}. {rec[:80]}...")

        stats = response.get('protocol_stats', {})
        print(f"   📊 Stats: {stats.get('mcp_calls', 0)} MCP calls, {stats.get('success_rate', 100):.1f}% success")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        print("   Check that all dependencies are installed:")
        print("   pip install langchain langgraph langchain-openai pydantic")

    print("\n🎯 NEXT STEPS:")
    print("1. Run: streamlit run app.py")
    print("2. Try the protocol toggle in the sidebar")
    print("3. Test different business queries")

if __name__ == "__main__":
    asyncio.run(test_mcp_protocol())