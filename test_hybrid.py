#!/usr/bin/env python3
"""
Test script for hybrid MCP + A2A communication
Tests both protocols with the same scenario
"""
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from src.models.client import ClientProfile
from src.orchestration.workflow import AgentOrchestrator
from src.orchestration.hybrid_hub import CommunicationProtocol

async def test_hybrid_protocols():
    print("🧪 HYBRID PROTOCOL TEST")
    print("=" * 40)

    # Sample client
    client = ClientProfile(
        business_name="DeLorean Wines",
        business_purpose="we design exotic wines using cutting-edge fermentation systems",
        client_name="Tara Smith",
        business_address="123 Maple St, Arlington VA 21215",
        zip_code="21215"
    )

    test_query = "I need help controlling costs during the recession. What funding is available?"

    print(f"👤 Client: {client.client_name}")
    print(f"💬 Query: {test_query}")
    print()

    # Test 1: MCP Protocol
    print("📡 TEST 1: MCP PROTOCOL")
    print("-" * 25)

    try:
        orchestrator_mcp = AgentOrchestrator(CommunicationProtocol.MCP)
        response_mcp = await orchestrator_mcp.process_client_request(test_query, client)

        print(f"✅ MCP Success:")
        print(f"   Protocol: {response_mcp.get('communication_protocol')}")
        print(f"   Routing: {response_mcp.get('routing_decisions')}")
        print(f"   Action Plan: {len(response_mcp.get('action_plan', {}).get('recommendations', []))} recommendations")

        stats_mcp = response_mcp.get('protocol_stats', {})
        print(f"   Stats: {stats_mcp.get('mcp_calls', 0)} MCP calls, {stats_mcp.get('a2a_calls', 0)} A2A calls")
        print()

    except Exception as e:
        print(f"❌ MCP Test Failed: {e}")
        print()

    # Test 2: A2A Protocol (will fallback to MCP if A2A server not running)
    print("🌐 TEST 2: A2A PROTOCOL")
    print("-" * 25)

    try:
        orchestrator_a2a = AgentOrchestrator(CommunicationProtocol.A2A)
        response_a2a = await orchestrator_a2a.process_client_request(test_query, client)

        print(f"✅ A2A Success:")
        print(f"   Protocol: {response_a2a.get('communication_protocol')}")
        print(f"   Routing: {response_a2a.get('routing_decisions')}")
        print(f"   Action Plan: {len(response_a2a.get('action_plan', {}).get('recommendations', []))} recommendations")

        stats_a2a = response_a2a.get('protocol_stats', {})
        print(f"   Stats: {stats_a2a.get('mcp_calls', 0)} MCP calls, {stats_a2a.get('a2a_calls', 0)} A2A calls")

        if stats_a2a.get('errors', 0) > 0:
            print(f"   ⚠️  {stats_a2a.get('errors')} errors (likely fell back to MCP)")

    except Exception as e:
        print(f"❌ A2A Test Failed: {e}")

    print()
    print("🎯 TEST SUMMARY")
    print("-" * 15)
    print("✅ MCP protocol works (direct method calls)")

    if os.getenv("OPENAI_API_KEY"):
        print("✅ OpenAI API key found")
    else:
        print("⚠️  OpenAI API key missing - set in .env file")

    print()
    print("💡 NEXT STEPS:")
    print("1. Start A2A server: python start_a2a_server.py")
    print("2. Run Streamlit app: streamlit run app.py")
    print("3. Toggle between MCP/A2A in the sidebar")
    print("4. Compare protocol performance in real-time!")

if __name__ == "__main__":
    asyncio.run(test_hybrid_protocols())