import streamlit as st
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from src.models.client import ClientProfile
from src.orchestration.workflow import AgentOrchestrator
from src.orchestration.hybrid_hub import CommunicationProtocol
from src.api.thermostat import mock_thermostat
import json

# Page config
st.set_page_config(
    page_title="Marichi Agent Orchestration Demo",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if 'orchestrator' not in st.session_state:
    st.session_state.orchestrator = AgentOrchestrator(CommunicationProtocol.MCP)

if 'protocol' not in st.session_state:
    st.session_state.protocol = CommunicationProtocol.MCP

if 'client_profile' not in st.session_state:
    # Default client profile
    st.session_state.client_profile = ClientProfile(
        business_name="DeLorean Wines",
        business_purpose="we design exotic wines using cutting-edge fermentation systems",
        client_name="Tara Smith",
        business_address="123 Maple St, Arlington VA 21215",
        zip_code="21215"
    )

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Title and header
st.title("🤖 Marichi Agent Orchestration System")
st.markdown("*Multi-agent business operations assistant with Grant and Finance agents*")

# Sidebar - Client Profile
with st.sidebar:
    st.header("👤 Client Profile")

    business_name = st.text_input("Business Name", value=st.session_state.client_profile.business_name)
    client_name = st.text_input("Client Name", value=st.session_state.client_profile.client_name)
    business_purpose = st.text_area("Business Purpose", value=st.session_state.client_profile.business_purpose)
    business_address = st.text_input("Business Address", value=st.session_state.client_profile.business_address)
    zip_code = st.text_input("ZIP Code", value=st.session_state.client_profile.zip_code)

    if st.button("Update Profile"):
        st.session_state.client_profile = ClientProfile(
            business_name=business_name,
            business_purpose=business_purpose,
            client_name=client_name,
            business_address=business_address,
            zip_code=zip_code
        )
        st.success("Profile updated!")

    st.divider()

    # Protocol Selection
    st.header("🔄 Communication Protocol")

    protocol_option = st.selectbox(
        "Choose Protocol:",
        options=["MCP", "A2A"],
        index=0 if st.session_state.protocol == CommunicationProtocol.MCP else 1,
        help="MCP: Direct method calls | A2A: HTTP/JSON-RPC"
    )

    new_protocol = CommunicationProtocol.MCP if protocol_option == "MCP" else CommunicationProtocol.A2A

    if new_protocol != st.session_state.protocol:
        st.session_state.protocol = new_protocol
        st.session_state.orchestrator.switch_protocol(new_protocol)
        st.success(f"Switched to {protocol_option} protocol!")
        st.rerun()

    st.write(f"**Current Protocol:** {st.session_state.protocol.value.upper()}")

    st.divider()

    # System status
    st.header("⚡ System Status")
    status = st.session_state.orchestrator.get_system_status()

    # Show MCP agents
    if "mcp_agents" in status:
        st.subheader("📡 MCP Agents")
        for agent, state in status["mcp_agents"].items():
            st.write(f"🟢 {agent.title()}: {state}")

    # Show A2A agents
    if "a2a_agents" in status:
        st.subheader("🌐 A2A Agents")
        for agent, endpoint in status["a2a_agents"].items():
            st.write(f"🔗 {agent.title()}: {endpoint}")

    # Protocol stats
    if "protocol_stats" in status:
        stats = status["protocol_stats"]
        st.subheader("📊 Communication Stats")
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("MCP Calls", stats.get("mcp_calls", 0))
            st.metric("A2A Calls", stats.get("a2a_calls", 0))
        with col_b:
            st.metric("Total Calls", stats.get("total_calls", 0))
            st.metric("Success Rate", f"{stats.get('success_rate', 100):.1f}%")

    # Thermostat status
    st.header("🌡️ Thermostat Status")
    thermostat_status = mock_thermostat.get_status()
    st.write(f"**Current:** {thermostat_status['current_temperature']}°F")
    st.write(f"**Target:** {thermostat_status['target_temperature']}°F")
    st.write(f"**Monthly Cost:** ${thermostat_status['estimated_monthly_cost']:.2f}")

# Main chat interface
col1, col2 = st.columns([2, 1])

with col1:
    st.header("💬 Chat with Marichi")

    # Chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.write(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask about cash flow, grants, or business operations..."):
        # Add user message to chat history
        st.session_state.chat_history.append({"role": "user", "content": prompt})

        # Display user message
        with st.chat_message("user"):
            st.write(prompt)

        # Process with orchestrator
        with st.chat_message("assistant"):
            with st.spinner("🔄 Marichi is coordinating with agents..."):
                try:
                    # Run async function
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    response = loop.run_until_complete(
                        st.session_state.orchestrator.process_client_request(
                            prompt, st.session_state.client_profile
                        )
                    )

                    # Display protocol info
                    st.info(f"🔄 Used {response.get('communication_protocol', 'unknown').upper()} protocol")

                    # Display response
                    if response.get("action_plan"):
                        action_plan = response["action_plan"]

                        st.subheader("📋 Action Plan")
                        for i, rec in enumerate(action_plan["recommendations"], 1):
                            st.write(f"{i}. {rec}")

                        if action_plan["estimated_savings"]:
                            st.success(f"💰 Estimated Monthly Savings: ${action_plan['estimated_savings']:.2f}")

                        if action_plan["grant_opportunities"]:
                            st.subheader("🎁 Grant Opportunities")
                            for grant in action_plan["grant_opportunities"]:
                                st.write(f"• {grant}")

                        st.subheader("✅ Next Steps")
                        for step in action_plan["next_steps"]:
                            st.write(f"• {step}")

                    # Show protocol stats if available
                    if response.get("protocol_stats"):
                        stats = response["protocol_stats"]
                        st.subheader("📊 Protocol Performance")
                        col_x, col_y = st.columns(2)
                        with col_x:
                            st.write(f"**MCP Calls:** {stats.get('mcp_calls', 0)}")
                            st.write(f"**A2A Calls:** {stats.get('a2a_calls', 0)}")
                        with col_y:
                            st.write(f"**Success Rate:** {stats.get('success_rate', 100):.1f}%")
                            st.write(f"**Errors:** {stats.get('errors', 0)}")

                    # Add assistant response to chat history
                    protocol_info = response.get('communication_protocol', 'unknown').upper()
                    response_text = f"Action plan generated using {protocol_info} protocol with {len(response['action_plan']['recommendations']) if response.get('action_plan') else 0} recommendations"
                    st.session_state.chat_history.append({"role": "assistant", "content": response_text})

                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {str(e)}"})

    # Quick action buttons
    st.subheader("🚀 Quick Actions")
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        if st.button("💸 Cash Flow Help", type="secondary"):
            st.rerun()

    with col_b:
        if st.button("⚡ Energy Analysis", type="secondary"):
            st.rerun()

    with col_c:
        if st.button("🎁 Find Grants", type="secondary"):
            st.rerun()

with col2:
    st.header("📊 Agent Activity")

    # Recent message history
    if hasattr(st.session_state.orchestrator, 'mcp_hub'):
        recent_messages = st.session_state.orchestrator.mcp_hub.get_message_history(5)

        if recent_messages:
            for msg in recent_messages[-3:]:  # Show last 3 messages
                with st.expander(f"{msg.sender} → {msg.receiver}", expanded=False):
                    st.write(f"**Type:** {msg.message_type}")
                    st.write(f"**Time:** {msg.timestamp}")
                    st.write(f"**Content:** {msg.content[:200]}...")

    # Thermostat controls
    st.header("🌡️ Quick Controls")

    current_temp = mock_thermostat.get_status()["target_temperature"]

    if st.button("🔽 Lower Temp (Save Energy)"):
        result = mock_thermostat.set_temperature(current_temp + 2, "Energy saving optimization")
        st.success(result["message"])
        st.rerun()

    if st.button("🔼 Increase Comfort"):
        result = mock_thermostat.set_temperature(current_temp - 1, "Comfort adjustment")
        st.info(result["message"])
        st.rerun()

    # Demo scenarios
    st.header("🎭 Demo Scenarios")

    if st.button("Demo: Cash Flow Query", type="primary"):
        demo_query = "I'm concerned about cash flow during the recession. What can I do to control costs?"
        st.session_state.chat_history.append({"role": "user", "content": demo_query})
        st.rerun()

    if st.button("Demo: Grant Search", type="primary"):
        demo_query = "Are there any grants available for my wine business in Arlington?"
        st.session_state.chat_history.append({"role": "user", "content": demo_query})
        st.rerun()

# Footer
st.markdown("---")
st.markdown("*Powered by LangChain, LangGraph, and Streamlit | Multi-agent orchestration demo*")