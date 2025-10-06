# Marichi Agent Orchestration System

A multi-agent orchestration engine for small business operations, featuring three specialized agents:

- **Marichi**: Lead coordinator agent handling client communication and routing
- **Grant Agent**: Finds funding opportunities based on location and business type
- **Finance Agent**: Analyzes bills and provides cost optimization recommendations

## Demo Scenario

The system demonstrates a wine business owner asking about cash flow control during a recession. The orchestration:

1. **Marichi** receives the query and routes to appropriate subordinate agents
2. **Finance Agent** analyzes electric bills, identifies summer spikes, and suggests thermostat optimization
3. **Grant Agent** finds location-specific grants for energy efficiency and agricultural businesses
4. **Marichi** synthesizes responses into an actionable plan with estimated savings

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment:**
   ```bash
   cp .env.example .env
   # Add your OPENAI_API_KEY to .env
   ```

3. **Test the system:**
   ```bash
   # Test both protocols
   python test_hybrid.py

   # Test original demo
   python run_demo.py
   ```

4. **Run with A2A protocol (optional):**
   ```bash
   # Terminal 1: Start A2A server
   python start_a2a_server.py

   # Terminal 2: Start Streamlit app
   streamlit run app.py
   ```

5. **Run with MCP only:**
   ```bash
   streamlit run app.py
   ```

## Architecture

### Agent Communication
- **Hybrid Protocol Support**: Both MCP and A2A protocols in a single system
- **MCP Protocol**: Direct method calls for fast local communication
- **A2A Protocol**: JSON-RPC 2.0 over HTTP for distributed agent communication
- **LangGraph Workflow**: Orchestrates the multi-step agent coordination process
- **Automatic Fallback**: A2A requests fallback to MCP if HTTP endpoints unavailable

### Data Sources
- **Mock Financial Data**: Simulates quarterly electric bills with seasonal patterns
- **Grant Database**: ZIP code-filtered grant opportunities
- **Thermostat API**: Mock smart thermostat for executing cost-saving actions

### Key Features
- ✅ **Hybrid Protocol Support**: Switch between MCP and A2A in real-time
- ✅ **Agent Cards**: A2A-compliant agent discovery and capability metadata
- ✅ **Protocol Statistics**: Monitor MCP vs A2A performance and success rates
- ✅ **Extensible agent architecture** (easy to add new business function agents)
- ✅ **ZIP code-based grant filtering**
- ✅ **Financial analysis with ROI calculations**
- ✅ **Mock API integrations** for demo purposes
- ✅ **Real-time chat interface** with protocol switching

## Demo Data

**Sample Client**: Tara Smith of DeLorean Wines, Arlington VA 21215
- Business uses fermentation systems causing summer energy spikes
- Eligible for energy efficiency and agricultural grants
- Potential savings: $150/month through thermostat optimization

## Technology Stack

- **Backend**: Python, LangChain, LangGraph
- **Frontend**: Streamlit
- **Communication**: Custom MCP implementation
- **APIs**: Mock thermostat, QuickBooks integration ready
- **Database**: Mock data (Supabase integration ready)

## Extension Points

The system is designed for easy expansion:

1. **New Agents**: Add to `src/agents/` and register with MCP hub
2. **Data Sources**: Replace mock data with real APIs in `src/data/`
3. **Workflows**: Extend LangGraph workflows in `src/orchestration/`
4. **UI**: Customize Streamlit interface in `app.py`

## Next Steps

- [ ] Integrate real Supabase database for grants
- [ ] Connect QuickBooks MCP for actual financial data
- [ ] Add real thermostat API integrations
- [ ] Implement user authentication and multi-tenant support
- [ ] Add more business function agents (Marketing, Legal, etc.)

---

*Powered by LangChain, LangGraph, and Streamlit*