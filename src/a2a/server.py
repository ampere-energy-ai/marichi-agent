from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import asyncio
import httpx
from datetime import datetime
import uuid

from ..agents.marichi import MarichiAgent
from ..agents.grant import GrantAgent
from ..agents.finance import FinanceAgent
from .agent_cards import AGENT_REGISTRY, get_agent_card

# JSON-RPC 2.0 Request/Response Models
class JsonRpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    method: str
    params: Optional[Dict[str, Any]] = None
    id: Optional[str] = None

class JsonRpcResponse(BaseModel):
    jsonrpc: str = "2.0"
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    id: Optional[str] = None

class JsonRpcError(BaseModel):
    code: int
    message: str
    data: Optional[Any] = None

class A2AServer:
    """A2A Protocol Server wrapping existing agents"""

    def __init__(self, port: int = 8000):
        self.port = port
        self.app = FastAPI(title="Marichi A2A Agent Server", version="1.0.0")
        self.agents = {}
        self.setup_middleware()
        self.setup_routes()
        self.initialize_agents()

    def setup_middleware(self):
        """Setup CORS and other middleware"""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    def initialize_agents(self):
        """Initialize all agents"""
        self.agents = {
            "marichi": MarichiAgent(),
            "grant": GrantAgent(),
            "finance": FinanceAgent()
        }

    def setup_routes(self):
        """Setup A2A protocol routes"""

        @self.app.get("/")
        async def root():
            return {"message": "Marichi A2A Agent Server", "protocol": "A2A v1.0"}

        @self.app.get("/a2a/agents")
        async def list_agents():
            """Discover available agents and their cards"""
            return {
                "agents": [card.dict() for card in AGENT_REGISTRY.values()],
                "count": len(AGENT_REGISTRY)
            }

        @self.app.get("/a2a/agents/{agent_name}/card")
        async def get_agent_card(agent_name: str):
            """Get specific agent card"""
            card = get_agent_card(agent_name)
            if not card:
                raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")
            return card.dict()

        @self.app.post("/a2a/{agent_name}")
        async def agent_endpoint(agent_name: str, request: JsonRpcRequest):
            """Main A2A agent communication endpoint"""

            if agent_name not in self.agents:
                return JsonRpcResponse(
                    id=request.id,
                    error=JsonRpcError(
                        code=-32601,
                        message=f"Agent '{agent_name}' not found"
                    ).dict()
                )

            try:
                agent = self.agents[agent_name]

                # Extract parameters
                params = request.params or {}
                query = params.get("query", "")
                context = params.get("context", {})

                # Process request with agent
                result = await agent.process_request(query, context)

                return JsonRpcResponse(
                    id=request.id,
                    result={
                        "response": result,
                        "agent": agent_name,
                        "timestamp": datetime.now().isoformat(),
                        "protocol": "A2A"
                    }
                )

            except Exception as e:
                return JsonRpcResponse(
                    id=request.id,
                    error=JsonRpcError(
                        code=-32603,
                        message="Internal error",
                        data=str(e)
                    ).dict()
                )

        @self.app.post("/a2a/{agent_name}/capability/{capability_name}")
        async def invoke_capability(agent_name: str, capability_name: str, request: JsonRpcRequest):
            """Invoke specific agent capability"""

            if agent_name not in self.agents:
                raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")

            agent_card = get_agent_card(agent_name)
            capability_names = [cap.name for cap in agent_card.capabilities]

            if capability_name not in capability_names:
                return JsonRpcResponse(
                    id=request.id,
                    error=JsonRpcError(
                        code=-32601,
                        message=f"Capability '{capability_name}' not found for agent '{agent_name}'"
                    ).dict()
                )

            try:
                agent = self.agents[agent_name]
                params = request.params or {}

                # Route to specific capability (simplified for demo)
                if capability_name == "grant_search" and agent_name == "grant":
                    query = f"Find grants for {params.get('business_type', 'business')} in {params.get('zip_code', 'unknown location')}"
                elif capability_name == "bill_analysis" and agent_name == "finance":
                    query = f"Analyze electric bills for {params.get('business_name', 'business')}"
                elif capability_name == "query_routing" and agent_name == "marichi":
                    query = params.get('query', '')
                else:
                    query = params.get('query', f'Execute {capability_name}')

                context = params.get('context', {})
                result = await agent.process_request(query, context)

                return JsonRpcResponse(
                    id=request.id,
                    result={
                        "response": result,
                        "agent": agent_name,
                        "capability": capability_name,
                        "timestamp": datetime.now().isoformat()
                    }
                )

            except Exception as e:
                return JsonRpcResponse(
                    id=request.id,
                    error=JsonRpcError(
                        code=-32603,
                        message="Internal error",
                        data=str(e)
                    ).dict()
                )

        @self.app.get("/health")
        async def health_check():
            """Health check endpoint"""
            return {
                "status": "healthy",
                "agents": list(self.agents.keys()),
                "timestamp": datetime.now().isoformat()
            }

class A2AClient:
    """A2A Protocol Client for agent-to-agent communication"""

    def __init__(self):
        self.client = httpx.AsyncClient()

    async def send_request(self, agent_url: str, method: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Send A2A request to another agent"""

        request = JsonRpcRequest(
            method=method,
            params=params,
            id=str(uuid.uuid4())
        )

        try:
            response = await self.client.post(
                agent_url,
                json=request.dict(),
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "jsonrpc": "2.0",
                    "error": {
                        "code": response.status_code,
                        "message": f"HTTP error: {response.status_code}"
                    },
                    "id": request.id
                }

        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "error": {
                    "code": -32603,
                    "message": f"Client error: {str(e)}"
                },
                "id": request.id
            }

    async def discover_agents(self, server_url: str = "http://localhost:8000") -> List[Dict]:
        """Discover available agents from A2A server"""
        try:
            response = await self.client.get(f"{server_url}/a2a/agents")
            if response.status_code == 200:
                return response.json().get("agents", [])
            return []
        except Exception as e:
            print(f"Agent discovery failed: {e}")
            return []

    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()

# Global A2A server instance
a2a_server = A2AServer()