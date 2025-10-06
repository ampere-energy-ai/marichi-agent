from typing import Any, Dict, List
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import BaseTool, tool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .base import BaseAgent
from ..models.client import ClientProfile
from ..data.grants import MOCK_GRANTS

class GrantAgent(BaseAgent):
    def __init__(self):
        super().__init__("Grant Agent")

    def _setup_tools(self) -> List[BaseTool]:
        @tool
        def find_grants_by_zip(zip_code: str) -> str:
            """Find available grants for a specific ZIP code"""
            eligible_grants = [
                grant for grant in MOCK_GRANTS
                if zip_code in grant["eligible_zip_codes"]
            ]

            if not eligible_grants:
                return f"No grants found for ZIP code {zip_code}"

            result = f"Found {len(eligible_grants)} grants for ZIP code {zip_code}:\n\n"
            for grant in eligible_grants:
                result += f"**{grant['name']}** (ID: {grant['id']})\n"
                result += f"- Amount: Up to ${grant['max_amount']:,}\n"
                result += f"- Description: {grant['description']}\n"
                result += f"- Deadline: {grant['application_deadline']}\n"
                result += f"- Requirements: {', '.join(grant['requirements'])}\n\n"

            return result

        @tool
        def check_grant_eligibility(business_type: str, zip_code: str) -> str:
            """Check which grants a business might be eligible for based on type and location"""
            eligible_grants = [
                grant for grant in MOCK_GRANTS
                if zip_code in grant["eligible_zip_codes"]
            ]

            if not eligible_grants:
                return f"No grants available for businesses in {zip_code}"

            recommendations = []
            for grant in eligible_grants:
                if ("wine" in business_type.lower() or "agricultural" in business_type.lower()) and "Agricultural" in grant["name"]:
                    recommendations.append((grant, "High match - Agricultural business"))
                elif "energy" in grant["name"].lower():
                    recommendations.append((grant, "Good match - Energy efficiency"))
                elif "HVAC" in grant["name"]:
                    recommendations.append((grant, "Potential match - Equipment upgrades"))

            if not recommendations:
                recommendations = [(eligible_grants[0], "General eligibility")]

            result = "Grant eligibility analysis:\n\n"
            for grant, reason in recommendations:
                result += f"**{grant['name']}** - {reason}\n"
                result += f"- Maximum award: ${grant['max_amount']:,}\n"
                result += f"- Application deadline: {grant['application_deadline']}\n\n"

            return result

        return [find_grants_by_zip, check_grant_eligibility]

    def _create_agent(self) -> AgentExecutor:
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are the Grant Agent, specializing in finding funding opportunities for small businesses.
            Your expertise includes:
            1. Searching grants by geographic location (ZIP code)
            2. Matching business types with appropriate funding programs
            3. Explaining eligibility requirements and application processes
            4. Providing actionable next steps for grant applications

            Always be specific about amounts, deadlines, and requirements.
            Focus on grants that are most relevant to the client's business type and location."""),
            ("user", "{input}"),
            ("assistant", "{agent_scratchpad}")
        ])

        agent = create_openai_functions_agent(llm, self.tools, prompt)
        return AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    async def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        client_info = ""
        if context and "client_profile" in context:
            profile = ClientProfile(**context["client_profile"])
            client_info = f"Client: {profile.client_name}, Business: {profile.business_name} ({profile.business_purpose}), ZIP: {profile.zip_code}\n"

        response = await self.agent.ainvoke({
            "input": f"{client_info}Request: {request}"
        })

        return response["output"]