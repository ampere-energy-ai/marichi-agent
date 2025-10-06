import asyncio
from typing import Dict, Any, List
try:
    from langgraph.graph import StateGraph, END
except ImportError:
    try:
        from langraph import StateGraph, END
    except ImportError:
        # Fallback for testing without langgraph
        class StateGraph:
            def __init__(self, state_class):
                self.state_class = state_class
            def add_node(self, name, func):
                pass
            def add_edge(self, from_node, to_node):
                pass
            def set_entry_point(self, node):
                pass
            def compile(self):
                return MockWorkflow()

        class MockWorkflow:
            async def ainvoke(self, state):
                # Simple mock that processes through the states
                await self.mock_marichi_initial_processing(state)
                await self.mock_route_to_subordinates(state)
                await self.mock_synthesize_response(state)
                return state

            async def mock_marichi_initial_processing(self, state):
                state.routing_decisions = ["finance", "grant"]
                return state

            async def mock_route_to_subordinates(self, state):
                state.finance_response = "Mock finance analysis: Reduce costs by $150/month"
                state.grant_response = "Mock grant opportunities: Energy efficiency grants available"
                return state

            async def mock_synthesize_response(self, state):
                return state

        END = "END"
from ..agents.marichi import MarichiAgent
from ..agents.grant import GrantAgent
from ..agents.finance import FinanceAgent
from ..models.client import ClientProfile, ActionPlan
from .hybrid_hub import HybridCommunicationHub, CommunicationProtocol

from typing import TypedDict

class OrchestrationState(TypedDict):
    client_query: str
    client_profile: dict
    marichi_response: str
    grant_response: str
    finance_response: str
    final_action_plan: dict
    routing_decisions: List[str]

class AgentOrchestrator:
    def __init__(self, protocol: CommunicationProtocol = CommunicationProtocol.MCP):
        self.communication_protocol = protocol
        self.hub = HybridCommunicationHub(default_protocol=protocol)
        self.marichi = MarichiAgent()
        self.grant_agent = GrantAgent()
        self.finance_agent = FinanceAgent()

        # Register agents with hybrid hub (supports both MCP and A2A)
        self.hub.register_agent("marichi", self.marichi)
        self.hub.register_agent("grant", self.grant_agent)
        self.hub.register_agent("finance", self.finance_agent)

        self.workflow = self._create_workflow()

    def _create_workflow(self):
        """Create LangGraph workflow for agent orchestration"""
        try:
            workflow = StateGraph(OrchestrationState)

            # Add nodes
            workflow.add_node("marichi_initial", self._marichi_initial_processing)
            workflow.add_node("route_to_subordinates", self._route_to_subordinates)
            workflow.add_node("synthesize_response", self._synthesize_response)

            # Add edges
            workflow.set_entry_point("marichi_initial")
            workflow.add_edge("marichi_initial", "route_to_subordinates")
            workflow.add_edge("route_to_subordinates", "synthesize_response")
            workflow.add_edge("synthesize_response", END)

            return workflow.compile()
        except Exception as e:
            print(f"⚠️  LangGraph workflow creation failed: {e}")
            return MockWorkflow()

    async def _marichi_initial_processing(self, state: OrchestrationState) -> OrchestrationState:
        """Initial processing by Marichi agent"""

        # Determine routing based on query content
        query_lower = state["client_query"].lower()
        if any(keyword in query_lower for keyword in ["cash flow", "recession", "funding", "money", "financial"]):
            state["routing_decisions"] = ["finance", "grant"]
        elif "grant" in query_lower or "funding" in query_lower:
            state["routing_decisions"] = ["grant"]
        elif "bill" in query_lower or "cost" in query_lower or "expense" in query_lower:
            state["routing_decisions"] = ["finance"]
        else:
            # Default: route to both for comprehensive analysis
            state["routing_decisions"] = ["finance", "grant"]

        print(f"🎯 Marichi routing decision: {state['routing_decisions']}")
        return state

    async def _route_to_subordinates(self, state: OrchestrationState) -> OrchestrationState:
        """Route query to appropriate subordinate agents"""
        context = {"client_profile": state["client_profile"]}

        # Send to subordinate agents based on routing decisions using hybrid hub
        if "finance" in state["routing_decisions"]:
            state["finance_response"] = await self.hub.send_message(
                "marichi", "finance", state["client_query"], context, self.communication_protocol
            )

        if "grant" in state["routing_decisions"]:
            state["grant_response"] = await self.hub.send_message(
                "marichi", "grant", state["client_query"], context, self.communication_protocol
            )

        return state

    async def _synthesize_response(self, state: OrchestrationState) -> OrchestrationState:
        """Synthesize responses from subordinates into action plan"""

        # Store subordinate responses in Marichi
        if state["finance_response"]:
            self.marichi.set_subordinate_response("finance", state["finance_response"])

        if state["grant_response"]:
            self.marichi.set_subordinate_response("grant", state["grant_response"])

        # Generate action plan
        action_plan = self.marichi.synthesize_action_plan()
        state["final_action_plan"] = action_plan.model_dump() if action_plan else {}

        return state

    async def process_client_request(self, query: str, client_profile: ClientProfile = None) -> Dict[str, Any]:
        """Process a client request through the full orchestration workflow"""

        # Initialize state as dictionary
        state: OrchestrationState = {
            "client_query": query,
            "client_profile": client_profile.model_dump() if client_profile else {},
            "marichi_response": "",
            "grant_response": "",
            "finance_response": "",
            "final_action_plan": {},
            "routing_decisions": []
        }

        print(f"🚀 Starting orchestration for query: '{query[:50]}...'")

        # Run workflow
        final_state = await self.workflow.ainvoke(state)

        # Prepare response
        response = {
            "query": query,
            "client": client_profile.client_name if client_profile else "Unknown",
            "routing_decisions": final_state["routing_decisions"],
            "subordinate_responses": {
                "finance": final_state["finance_response"],
                "grant": final_state["grant_response"]
            },
            "action_plan": final_state["final_action_plan"],
            "message_history": self.hub.get_message_history(),
            "communication_protocol": self.communication_protocol.value,
            "protocol_stats": self.hub.get_communication_stats()
        }

        return response

    def switch_protocol(self, protocol: CommunicationProtocol):
        """Switch communication protocol"""
        self.communication_protocol = protocol
        self.hub.set_default_protocol(protocol)
        print(f"🔄 Switched to {protocol.value.upper()} protocol")

    def get_system_status(self) -> Dict[str, Any]:
        """Get status of orchestration system"""
        return {
            **self.hub.get_agent_status(),
            "recent_messages": len(self.hub.get_message_history()),
            "workflow_status": "active",
            "current_protocol": self.communication_protocol.value
        }