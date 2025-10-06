import asyncio
from typing import Dict, Any, Optional
import json
from datetime import datetime

class MCPMessage:
    def __init__(self, sender: str, receiver: str, content: str, message_type: str = "request"):
        self.sender = sender
        self.receiver = receiver
        self.content = content
        self.message_type = message_type
        self.timestamp = datetime.now().isoformat()
        self.id = f"{sender}_{receiver}_{int(datetime.now().timestamp())}"

class MCPCommunicationHub:
    def __init__(self):
        self.agents = {}
        self.message_queue = asyncio.Queue()
        self.message_history = []

    def register_agent(self, agent_name: str, agent_instance):
        """Register an agent with the communication hub"""
        self.agents[agent_name] = agent_instance
        print(f"Agent '{agent_name}' registered with MCP hub")

    async def send_message(self, sender: str, receiver: str, content: str, context: Dict[str, Any] = None) -> str:
        """Send message from one agent to another"""
        if receiver not in self.agents:
            return f"Error: Agent '{receiver}' not found"

        message = MCPMessage(sender, receiver, content)
        self.message_history.append(message)

        print(f"🔄 MCP: {sender} → {receiver}")
        print(f"📝 Content: {content[:100]}...")

        # Process message with receiving agent
        try:
            response = await self.agents[receiver].process_request(content, context)

            # Create response message
            response_message = MCPMessage(receiver, sender, response, "response")
            self.message_history.append(response_message)

            return response
        except Exception as e:
            error_response = f"Error processing message: {str(e)}"
            error_message = MCPMessage(receiver, sender, error_response, "error")
            self.message_history.append(error_message)
            return error_response

    async def broadcast_message(self, sender: str, content: str, context: Dict[str, Any] = None) -> Dict[str, str]:
        """Send message to all agents except sender"""
        responses = {}

        for agent_name in self.agents:
            if agent_name != sender:
                response = await self.send_message(sender, agent_name, content, context)
                responses[agent_name] = response

        return responses

    def get_message_history(self, limit: int = 10) -> list:
        """Get recent message history"""
        return self.message_history[-limit:]

    def get_agent_status(self) -> Dict[str, str]:
        """Get status of all registered agents"""
        return {name: "active" for name in self.agents.keys()}