#!/usr/bin/env python3
"""
Demo script to test the Marichi Agent Orchestration System
Run this to verify all components work before starting the Streamlit app
"""
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from src.models.client import ClientProfile
from src.orchestration.workflow import AgentOrchestrator
from src.api.thermostat import mock_thermostat

async def run_demo():
    print("🚀 Starting Marichi Agent Orchestration Demo")
    print("=" * 50)

    # Initialize the orchestrator
    orchestrator = AgentOrchestrator()

    # Create sample client profile
    client = ClientProfile(
        business_name="DeLorean Wines",
        business_purpose="we design exotic wines using cutting-edge fermentation systems",
        client_name="Tara Smith",
        business_address="123 Maple St, Arlington VA 21215",
        zip_code="21215"
    )

    print(f"👤 Client: {client.client_name}")
    print(f"🏢 Business: {client.business_name}")
    print(f"📍 Location: {client.zip_code}")
    print()

    # Demo query about cash flow during recession
    demo_query = "I'm concerned about cash flow control during a recession. What can I do to manage costs and find funding?"

    print(f"💬 Query: {demo_query}")
    print()

    try:
        # Process the request
        response = await orchestrator.process_client_request(demo_query, client)

        print("📋 ORCHESTRATION RESULTS")
        print("=" * 30)
        print(f"🎯 Routing Decisions: {response['routing_decisions']}")
        print()

        # Display Finance Agent response
        if response['subordinate_responses']['finance']:
            print("💰 FINANCE AGENT RESPONSE:")
            print("-" * 25)
            print(response['subordinate_responses']['finance'][:300] + "...")
            print()

        # Display Grant Agent response
        if response['subordinate_responses']['grant']:
            print("🎁 GRANT AGENT RESPONSE:")
            print("-" * 22)
            print(response['subordinate_responses']['grant'][:300] + "...")
            print()

        # Display Action Plan
        if response['action_plan']:
            action_plan = response['action_plan']
            print("📋 FINAL ACTION PLAN:")
            print("-" * 20)
            print("Recommendations:")
            for i, rec in enumerate(action_plan['recommendations'], 1):
                print(f"  {i}. {rec[:100]}...")

            if action_plan['estimated_savings']:
                print(f"\n💰 Estimated Monthly Savings: ${action_plan['estimated_savings']}")

            print("\nGrant Opportunities:")
            for grant in action_plan['grant_opportunities']:
                print(f"  • {grant[:80]}...")

            print("\nNext Steps:")
            for step in action_plan['next_steps']:
                print(f"  • {step}")

        print("\n🌡️  THERMOSTAT DEMO:")
        print("-" * 15)
        current_status = mock_thermostat.get_status()
        print(f"Current: {current_status['current_temperature']}°F")
        print(f"Target: {current_status['target_temperature']}°F")
        print(f"Monthly Cost: ${current_status['estimated_monthly_cost']}")

        # Simulate thermostat adjustment
        adjustment = mock_thermostat.set_temperature(77, "Demo energy savings optimization")
        print(f"\n✅ {adjustment['message']}")

        print("\n🎉 Demo completed successfully!")
        print("Run 'streamlit run app.py' to start the interactive interface")

    except Exception as e:
        print(f"❌ Error during demo: {str(e)}")
        print("\nPlease check your OPENAI_API_KEY is set in .env file")

if __name__ == "__main__":
    # Check for required environment variables
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not found in environment")
        print("Create a .env file with your OpenAI API key to run the full demo")
        print("Example: OPENAI_API_KEY=your_key_here")
    else:
        asyncio.run(run_demo())