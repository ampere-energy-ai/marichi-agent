from typing import Any, Dict, List
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import BaseTool, tool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .base import BaseAgent
from ..models.client import ClientProfile
from ..data.financial import MOCK_FINANCIAL_DATA

class FinanceAgent(BaseAgent):
    def __init__(self):
        super().__init__("Finance Agent")

    def _setup_tools(self) -> List[BaseTool]:
        @tool
        def analyze_electric_bills(business_name: str) -> str:
            """Analyze electric bill patterns and identify cost-saving opportunities"""
            data = MOCK_FINANCIAL_DATA

            # Calculate quarterly averages
            quarterly_averages = []
            for quarter in data["quarterly_data"]:
                avg = sum(quarter["bills"]) / len(quarter["bills"])
                quarterly_averages.append((quarter["quarter"], avg))

            # Find peak usage and calculate potential savings
            peak_quarter = max(quarterly_averages, key=lambda x: x[1])
            baseline_avg = min(quarterly_averages, key=lambda x: x[1])[1]
            excess_cost = peak_quarter[1] - baseline_avg

            analysis = f"""Electric Bill Analysis for {business_name}:

📊 **Usage Pattern Summary:**
- Annual Total: ${data['annual_total']:,.2f}
- Peak Month: {data['peak_month']} (${data['peak_bill']:.2f})
- Equipment Age: {data['equipment']['age_years']} years

📈 **Quarterly Breakdown:**
"""
            for quarter, avg in quarterly_averages:
                status = "🔴 HIGH" if avg > baseline_avg * 1.5 else "🟡 MODERATE" if avg > baseline_avg * 1.2 else "🟢 NORMAL"
                analysis += f"- {quarter}: ${avg:.2f}/month {status}\n"

            analysis += f"""
🚨 **Key Finding:** Summer spike of ${excess_cost:.2f}/month above baseline

💡 **Equipment Analysis:**
- {data['equipment']['fermentation_tanks']} fermentation tanks
- {data['equipment']['cooling_systems']} cooling systems
- Age: {data['equipment']['age_years']} years ({data['equipment']['efficiency_rating']})

💰 **Savings Opportunities:**
1. Thermostat optimization: Est. $150/month savings
2. Equipment upgrade: Est. $200/month with Energy Star systems
3. Peak hour management: Est. $75/month with load shifting

Total Potential Annual Savings: $5,100
"""
            return analysis

        @tool
        def recommend_cost_controls(business_type: str) -> str:
            """Provide specific cost control recommendations based on business type"""
            if "wine" in business_type.lower() or "fermentation" in business_type.lower():
                return """Cost Control Recommendations for Wine/Fermentation Business:

🌡️ **Temperature Management:**
- Reduce cooling system setpoint by 2°F (industry safe range)
- Implement smart scheduling for non-critical cooling periods
- Estimated savings: $150/month

⚡ **Energy Efficiency Upgrades:**
- Replace aging cooling systems with Energy Star models
- Install programmable thermostats with remote monitoring
- Add insulation around fermentation tanks
- Estimated total investment: $8,000-12,000
- Annual savings: $2,400-3,000
- ROI: 3-4 years

⏰ **Operational Optimizations:**
- Schedule energy-intensive operations during off-peak hours
- Implement variable speed drives on cooling equipment
- Regular maintenance schedules to maintain efficiency
- Estimated savings: $75/month

📊 **Monitoring & Control:**
- Install smart meters for real-time usage tracking
- Set up automated alerts for unusual consumption spikes
- Monthly energy audits and optimization reviews
"""
            else:
                return """General Cost Control Recommendations:

💡 Basic energy efficiency measures
⚡ Equipment upgrades and maintenance
📊 Usage monitoring and optimization
"""

        @tool
        def calculate_roi_scenarios(investment_amount: float, monthly_savings: float) -> str:
            """Calculate return on investment for various energy efficiency scenarios"""
            if monthly_savings <= 0 or investment_amount <= 0:
                return "Invalid input: Investment amount and monthly savings must be positive"

            annual_savings = monthly_savings * 12
            roi_months = investment_amount / monthly_savings
            roi_years = roi_months / 12

            scenarios = f"""ROI Analysis for Energy Efficiency Investment:

💰 **Investment:** ${investment_amount:,.2f}
📈 **Monthly Savings:** ${monthly_savings:.2f}
📅 **Annual Savings:** ${annual_savings:.2f}

⏱️  **Payback Period:** {roi_years:.1f} years ({roi_months:.0f} months)

🎯 **5-Year Financial Impact:**
- Total Savings: ${annual_savings * 5:,.2f}
- Net Profit: ${(annual_savings * 5) - investment_amount:,.2f}
- ROI: {((annual_savings * 5) / investment_amount - 1) * 100:.0f}%

✅ **Recommendation:** {'Excellent investment' if roi_years < 3 else 'Good investment' if roi_years < 5 else 'Consider alternatives'}
"""
            return scenarios

        return [analyze_electric_bills, recommend_cost_controls, calculate_roi_scenarios]

    def _create_agent(self) -> AgentExecutor:
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are the Finance Agent, specializing in financial analysis and cost optimization for small businesses.
            Your expertise includes:
            1. Analyzing utility bills and identifying cost patterns
            2. Recommending energy efficiency improvements with ROI calculations
            3. Providing actionable cost control strategies
            4. Calculating financial impacts of proposed changes

            Always provide specific numbers, estimated savings, and practical implementation steps.
            Focus on immediate actions the business can take to reduce costs."""),
            ("user", "{input}"),
            ("assistant", "{agent_scratchpad}")
        ])

        agent = create_openai_functions_agent(llm, self.tools, prompt)
        return AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    async def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        client_info = ""
        if context and "client_profile" in context:
            profile = ClientProfile(**context["client_profile"])
            client_info = f"Client: {profile.client_name}, Business: {profile.business_name} ({profile.business_purpose})\n"

        response = await self.agent.ainvoke({
            "input": f"{client_info}Request: {request}"
        })

        return response["output"]