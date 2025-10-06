from typing import Any, Dict, List
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import BaseTool, tool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .base import BaseAgent
from ..models.client import ClientProfile, ActionPlan

class MarichiAgent(BaseAgent):
    def __init__(self):
        super().__init__("Marichi")
        self.client_profile: ClientProfile = None
        self.subordinate_responses: Dict[str, str] = {}

    def _setup_tools(self) -> List[BaseTool]:
        @tool
        def route_to_grant_agent(query: str) -> str:
            """Route cash flow or funding questions to the grant agent"""
            return f"Routing to Grant Agent: {query}"

        @tool
        def route_to_finance_agent(query: str) -> str:
            """Route financial analysis questions to the finance agent"""
            return f"Routing to Finance Agent: {query}"

        @tool
        def create_action_plan(recommendations: str, grants: str) -> str:
            """Create comprehensive action plan from subordinate agent responses"""
            return f"Action Plan created from: Finance - {recommendations}, Grants - {grants}"

        return [route_to_grant_agent, route_to_finance_agent, create_action_plan]

    def _create_agent(self) -> AgentExecutor:
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are Marichi, the lead business operations agent. Your role is to:
            1. Understand client needs and route queries to appropriate subordinate agents
            2. Manage client profiles and onboarding
            3. Synthesize responses from subordinates into actionable plans
            4. Communicate clearly with clients

            You have access to Grant and Finance agents. Route queries appropriately:
            - Cash flow, funding, grants → Grant Agent
            - Bills, expenses, financial analysis → Finance Agent

            Always be professional and solution-focused."""),
            ("user", "{input}"),
            ("assistant", "{agent_scratchpad}")
        ])

        agent = create_openai_functions_agent(llm, self.tools, prompt)
        return AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    async def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        if context and "client_profile" in context:
            self.client_profile = ClientProfile(**context["client_profile"])

        response = await self.agent.ainvoke({
            "input": f"Client: {self.client_profile.client_name if self.client_profile else 'Unknown'}\n"
                    f"Business: {self.client_profile.business_name if self.client_profile else 'Unknown'}\n"
                    f"Query: {request}"
        })

        return response["output"]

    def set_subordinate_response(self, agent_name: str, response: str):
        """Store response from subordinate agent"""
        self.subordinate_responses[agent_name] = response

    def synthesize_action_plan(self) -> ActionPlan:
        """Create action plan from all subordinate responses"""
        recommendations = []
        grant_opportunities = []
        next_steps = []
        estimated_savings = 0.0

        if "finance" in self.subordinate_responses:
            recommendations.append(self.subordinate_responses["finance"])
            estimated_savings = 150.0  # Mock value

        if "grant" in self.subordinate_responses:
            grant_opportunities.append(self.subordinate_responses["grant"])

        next_steps = [
            "Review recommended energy efficiency measures",
            "Apply for identified grant opportunities",
            "Schedule thermostat adjustment",
            "Monitor monthly bill reductions"
        ]

        return ActionPlan(
            recommendations=recommendations,
            estimated_savings=estimated_savings,
            grant_opportunities=grant_opportunities,
            next_steps=next_steps
        )