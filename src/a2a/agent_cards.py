from typing import Dict, List, Optional
from pydantic import BaseModel, HttpUrl
from datetime import datetime

class AgentCapability(BaseModel):
    name: str
    description: str
    input_schema: Optional[Dict] = None
    output_schema: Optional[Dict] = None

class AgentCard(BaseModel):
    """A2A Agent Card following the protocol specification"""
    name: str
    description: str
    version: str = "1.0.0"
    agent_id: str
    service_endpoint: HttpUrl
    capabilities: List[AgentCapability]
    supported_protocols: List[str] = ["a2a", "mcp"]
    authentication: Optional[Dict] = None
    created_at: str = datetime.now().isoformat()

# Marichi Agent Card
MARICHI_CARD = AgentCard(
    name="Marichi",
    description="Lead business operations coordinator that manages client profiles and routes queries to specialized subordinate agents",
    agent_id="marichi-coordinator-v1",
    service_endpoint="http://localhost:8001/a2a/marichi",
    capabilities=[
        AgentCapability(
            name="client_onboarding",
            description="Collect and manage client business profiles including demographic and operational information",
            input_schema={
                "type": "object",
                "properties": {
                    "business_name": {"type": "string"},
                    "client_name": {"type": "string"},
                    "business_purpose": {"type": "string"},
                    "business_address": {"type": "string"},
                    "zip_code": {"type": "string"}
                }
            }
        ),
        AgentCapability(
            name="query_routing",
            description="Analyze client queries and route to appropriate subordinate agents (grant, finance)",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "client_profile": {"type": "object"}
                }
            }
        ),
        AgentCapability(
            name="action_planning",
            description="Synthesize subordinate agent responses into comprehensive action plans",
            input_schema={
                "type": "object",
                "properties": {
                    "subordinate_responses": {"type": "object"},
                    "client_context": {"type": "object"}
                }
            }
        )
    ]
)

# Grant Agent Card
GRANT_CARD = AgentCard(
    name="Grant Agent",
    description="Specialized agent for finding and matching grant opportunities based on business type and geographic location",
    agent_id="grant-specialist-v1",
    service_endpoint="http://localhost:8002/a2a/grant",
    capabilities=[
        AgentCapability(
            name="grant_search",
            description="Search available grants filtered by ZIP code and business type",
            input_schema={
                "type": "object",
                "properties": {
                    "zip_code": {"type": "string"},
                    "business_type": {"type": "string"},
                    "query": {"type": "string"}
                }
            }
        ),
        AgentCapability(
            name="eligibility_analysis",
            description="Analyze business eligibility for specific grant programs",
            input_schema={
                "type": "object",
                "properties": {
                    "business_profile": {"type": "object"},
                    "grant_requirements": {"type": "array"}
                }
            }
        ),
        AgentCapability(
            name="application_guidance",
            description="Provide guidance on grant application processes and requirements",
            input_schema={
                "type": "object",
                "properties": {
                    "grant_id": {"type": "string"},
                    "business_context": {"type": "object"}
                }
            }
        )
    ]
)

# Finance Agent Card
FINANCE_CARD = AgentCard(
    name="Finance Agent",
    description="Financial analysis specialist focused on cost optimization, bill analysis, and ROI calculations",
    agent_id="finance-analyst-v1",
    service_endpoint="http://localhost:8003/a2a/finance",
    capabilities=[
        AgentCapability(
            name="bill_analysis",
            description="Analyze electric bills and identify cost patterns and savings opportunities",
            input_schema={
                "type": "object",
                "properties": {
                    "business_name": {"type": "string"},
                    "bill_data": {"type": "object"},
                    "timeframe": {"type": "string"}
                }
            }
        ),
        AgentCapability(
            name="cost_optimization",
            description="Recommend specific cost control measures based on business type and usage patterns",
            input_schema={
                "type": "object",
                "properties": {
                    "business_type": {"type": "string"},
                    "current_costs": {"type": "object"},
                    "optimization_goals": {"type": "array"}
                }
            }
        ),
        AgentCapability(
            name="roi_calculation",
            description="Calculate return on investment for proposed efficiency improvements",
            input_schema={
                "type": "object",
                "properties": {
                    "investment_amount": {"type": "number"},
                    "expected_savings": {"type": "number"},
                    "timeframe": {"type": "string"}
                }
            }
        )
    ]
)

# Agent Card Registry
AGENT_REGISTRY = {
    "marichi": MARICHI_CARD,
    "grant": GRANT_CARD,
    "finance": FINANCE_CARD
}

def get_agent_card(agent_name: str) -> Optional[AgentCard]:
    """Get agent card by name"""
    return AGENT_REGISTRY.get(agent_name.lower())

def list_all_agents() -> List[AgentCard]:
    """Get all registered agent cards"""
    return list(AGENT_REGISTRY.values())

def discover_agent_capabilities(agent_name: str) -> List[str]:
    """Get list of capability names for an agent"""
    card = get_agent_card(agent_name)
    if card:
        return [cap.name for cap in card.capabilities]
    return []