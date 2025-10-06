import asyncio
from typing import Dict, Any, Optional, List
from enum import Enum
import httpx

from .mcp_server import MCPCommunicationHub
from ..a2a.server import A2AClient
from ..a2a.agent_cards import get_agent_card, AGENT_REGISTRY

class CommunicationProtocol(Enum):
    MCP = "mcp"
    A2A = "a2a"

class HybridCommunicationHub:
    """Hybrid communication hub supporting both MCP and A2A protocols"""

    def __init__(self, default_protocol: CommunicationProtocol = CommunicationProtocol.MCP):
        self.default_protocol = default_protocol
        self.mcp_hub = MCPCommunicationHub()
        self.a2a_client = A2AClient()
        self.agent_endpoints = {}
        self.protocol_stats = {"mcp_calls": 0, "a2a_calls": 0, "errors": 0}

    def register_agent(self, agent_name: str, agent_instance, protocol: CommunicationProtocol = None):
        """Register an agent with both MCP and A2A capabilities"""

        # Always register with MCP for backward compatibility
        self.mcp_hub.register_agent(agent_name, agent_instance)

        # Set up A2A endpoint if available
        if protocol == CommunicationProtocol.A2A or protocol is None:
            card = get_agent_card(agent_name)
            if card:
                self.agent_endpoints[agent_name] = str(card.service_endpoint)

        print(f"🔄 Agent '{agent_name}' registered with Hybrid Hub (MCP + A2A)")

    async def send_message(self,
                          sender: str,
                          receiver: str,
                          content: str,
                          context: Dict[str, Any] = None,
                          protocol: CommunicationProtocol = None) -> str:
        """Send message using specified protocol (MCP or A2A)"""

        protocol = protocol or self.default_protocol

        try:
            if protocol == CommunicationProtocol.MCP:
                self.protocol_stats["mcp_calls"] += 1
                print(f"📡 Using MCP: {sender} → {receiver}")
                return await self.mcp_hub.send_message(sender, receiver, content, context)

            elif protocol == CommunicationProtocol.A2A:
                self.protocol_stats["a2a_calls"] += 1
                print(f"🌐 Using A2A: {sender} → {receiver}")
                return await self._send_a2a_message(sender, receiver, content, context)

        except Exception as e:
            self.protocol_stats["errors"] += 1
            print(f"❌ Communication error ({protocol.value}): {e}")

            # Fallback to MCP if A2A fails
            if protocol == CommunicationProtocol.A2A:
                print(f"🔄 Falling back to MCP for {sender} → {receiver}")
                return await self.mcp_hub.send_message(sender, receiver, content, context)

            raise e

    async def _send_a2a_message(self, sender: str, receiver: str, content: str, context: Dict[str, Any] = None) -> str:
        """Send message via A2A protocol"""

        if receiver not in self.agent_endpoints:
            raise Exception(f"No A2A endpoint registered for agent '{receiver}'")

        endpoint = self.agent_endpoints[receiver]

        params = {
            "query": content,
            "context": context or {},
            "sender": sender
        }

        response = await self.a2a_client.send_request(
            agent_url=endpoint,
            method="process_request",
            params=params
        )

        if "error" in response:
            raise Exception(f"A2A error: {response['error']['message']}")

        return response.get("result", {}).get("response", "No response")

    async def broadcast_message(self,
                               sender: str,
                               content: str,
                               context: Dict[str, Any] = None,
                               protocol: CommunicationProtocol = None) -> Dict[str, str]:
        """Broadcast message to all agents except sender"""

        protocol = protocol or self.default_protocol
        responses = {}

        if protocol == CommunicationProtocol.MCP:
            return await self.mcp_hub.broadcast_message(sender, content, context)

        elif protocol == CommunicationProtocol.A2A:
            # A2A broadcast to available endpoints
            for agent_name in self.agent_endpoints:
                if agent_name != sender:
                    try:
                        response = await self.send_message(
                            sender, agent_name, content, context, CommunicationProtocol.A2A
                        )
                        responses[agent_name] = response
                    except Exception as e:
                        responses[agent_name] = f"Error: {str(e)}"

        return responses

    async def discover_a2a_agents(self, server_url: str = "http://localhost:8000") -> List[Dict]:
        """Discover available A2A agents"""
        try:
            agents = await self.a2a_client.discover_agents(server_url)
            print(f"🔍 Discovered {len(agents)} A2A agents")
            return agents
        except Exception as e:
            print(f"❌ A2A discovery failed: {e}")
            return []

    def get_communication_stats(self) -> Dict[str, Any]:
        """Get communication statistics"""
        total_calls = self.protocol_stats["mcp_calls"] + self.protocol_stats["a2a_calls"]

        return {
            **self.protocol_stats,
            "total_calls": total_calls,
            "default_protocol": self.default_protocol.value,
            "registered_agents": {
                "mcp": list(self.mcp_hub.agents.keys()),
                "a2a": list(self.agent_endpoints.keys())
            },
            "success_rate": ((total_calls - self.protocol_stats["errors"]) / max(1, total_calls)) * 100
        }

    def set_default_protocol(self, protocol: CommunicationProtocol):
        """Change the default communication protocol"""
        self.default_protocol = protocol
        print(f"🔄 Default protocol changed to: {protocol.value.upper()}")

    def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all registered agents across protocols"""
        mcp_status = self.mcp_hub.get_agent_status()

        a2a_status = {}
        for agent_name, endpoint in self.agent_endpoints.items():
            a2a_status[agent_name] = f"available at {endpoint}"

        return {
            "mcp_agents": mcp_status,
            "a2a_agents": a2a_status,
            "protocol_stats": self.get_communication_stats()
        }

    def get_message_history(self, limit: int = 10) -> List[Any]:
        """Get message history from MCP hub (A2A messages are handled by HTTP logs)"""
        return self.mcp_hub.get_message_history(limit)

    async def close(self):
        """Clean up resources"""
        await self.a2a_client.close()