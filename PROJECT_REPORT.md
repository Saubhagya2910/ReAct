# ReAct Agent Project Report

## 1. Introduction

### What is the ReAct Framework?
**ReAct (Reasoning + Acting)** is a framework that enables language models to combine reasoning and action to solve complex problems. The key innovation is that the LLM can:
- **Think** through a problem (reasoning)
- **Use tools** to gather information (acting)
- **Iterate** based on observations to reach a conclusion

### Why Combining Reasoning (LLM) and Acting (Tools) is Powerful
Traditional LLMs have limitations:
- **Knowledge Cutoff**: Can only use training data
- **Real-time Information**: Cannot access current web data
- **Calculations**: Prone to arithmetic errors

By combining with tools:
- LLM handles complex reasoning and decision-making
- Tools handle data retrieval, calculations, and real-time information
- Agent can iteratively refine answers based on observations

**Example Flow:**
```
User: "What is the weather in Canada and what is the latest news about it?"
         ↓
LLM Thinks: "I need weather info and recent news"
         ↓
Agent Decides: "Call weather_tool for Canada"
         ↓
Weather Tool Returns: "8.52°C, scattered clouds"
         ↓
Agent Decides: "Now call web_search for Canada weather news"
         ↓
Web Search Returns: "Recent news snippets about weather"
         ↓
LLM Reasons Over Results: "Combine the data into final answer"
         ↓
Final Answer: "Canada is experiencing 8.52°C with scattered clouds. Recent news indicates..."
```

---

## 2. Environment Setup

### Required Libraries
```
langchain==1.2.6
langchain-core==1.2.7
langchain-community==0.4.1
openai==2.15.0
elasticsearch==8.0.0
python-dotenv==1.2.1
gradio==6.3.0
requests==2.32.5
ddgs==9.10.0
```

### API Keys Configuration
**File:** `.env`
```
OPENAI_API_KEY=your_openai_key_here
WEATHER_API_KEY=your_weather_api_key_here
```

### LLM Initialization Test
```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)
response = llm.invoke("What is 2+2?")
print(response.content)  # Output: "4"
```

---

## 3. Agent Design

### Prompt Template Used
The agent uses the ReAct prompt from LangChain Hub:
```
"hwchase17/react"
```

This prompt instructs the LLM to follow the format:
```
Thought: I need to think about what to do
Action: [tool_name]
Action Input: [input_to_tool]
Observation: [tool_output]
... (repeat as needed)
Final Answer: [final_response_to_user]
```

### Decision-Making Rules
The LLM (GPT-3.5-turbo) automatically decides:
1. **Tool Selection**: Should I use weather_tool, web_search_tool, or answer directly?
2. **Input Parameters**: What parameters should I pass to the tool?
3. **Iteration**: Do I need more information, or can I provide the final answer?

**Example Decision Tree:**
```
User asks about "weather in Canada"
  → LLM Recognizes: weather_tool is needed
  → Calls: weather_tool("Canada")
  → Receives: "8.52°C, scattered clouds"
  → Decides: I have enough info
  → Returns: Final Answer

User asks about "latest news about AI chips"
  → LLM Recognizes: web_search_tool is needed
  → Calls: web_search_tool("latest news AI chips")
  → Receives: Search results
  → Decides: I have enough info
  → Returns: Final Answer with summarized results
```

---

## 4. Tool Development

### Web Search Tool
**File:** `tools/web_search.py`

- **Input:** Search query (string)
- **Output:** Top 2-3 results (titles + snippets)
- **Implementation:** DuckDuckGo Scraper (DDGS) API
- **Purpose:** Retrieve real-time information from the web

```python
def web_search(query: str) -> str:
    """Search web and return top results"""
    results = DDGS().text(query, max_results=3)
    return format_results(results)
```

### Weather Tool
**File:** `tools/weather.py`

- **Input:** Location (city name)
- **Output:** Current weather (temperature, conditions)
- **Implementation:** OpenWeatherMap API
- **Purpose:** Get real-time weather information

```python
def get_weather(location: str) -> str:
    """Get current weather for location"""
    response = requests.get(
        f"https://api.openweathermap.org/data/2.5/weather?q={location}&appid={API_KEY}"
    )
    return extract_weather_info(response.json())
```

---

## 5. Agent Loop Implementation

### ReAct Loop Flow
The agent follows this pattern:

```
┌─────────────────────────────────┐
│ 1. User Query                    │
│    "What's weather in Canada?"   │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│ 2. LLM Reasoning (Thought)       │
│ "I need to get weather data"     │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│ 3. Action Selection              │
│ Action: weather_tool             │
│ Action Input: "Canada"           │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│ 4. Tool Execution                │
│ Returns: "8.52°C, scattered"     │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│ 5. Observation                   │
│ "Received weather data"          │
└──────────────┬──────────────────┘
               │
       ┌───────┴────────┐
       │                │
       NO             YES (enough info)
       │                │
   Loop back          Final Answer
   to step 2
```

### Code Implementation
**File:** `agent_langchain.py`

```python
def run(self, user_input: str) -> dict:
    # Invoke agent with user input
    result = self.agent_executor.invoke({"input": user_input})
    return {
        "final_answer": result["output"],
        "agent_output": result
    }
```

---

## 6. Running Example Scenarios

### Example 1: Direct Answer (No Tool Needed)
```
User: "What is the capital of France?"

Thought: The user is asking about capital of France. I know this from my training data.
Action: No action needed
Final Answer: "The capital of France is Paris."
```

### Example 2: Weather Query (Tool Usage)
```
User: "What's the weather in Bangalore today?"

Thought: I need to get the current weather in Bangalore. I should use the weather tool.
Action: weather_tool
Action Input: "Bangalore"
Observation: Current weather in Bangalore: 28°C, partly cloudy
Thought: I have the weather information needed.
Final Answer: "The current weather in Bangalore is 28°C with partly cloudy conditions."
```

### Example 3: Web Search Query (Tool Usage)
```
User: "What's the latest news about AI chips?"

Thought: I need current information about AI chips. I should search the web.
Action: web_search_tool
Action Input: "latest news AI chips"
Observation: [Search results with recent news about AI chips]
Thought: I have the latest information.
Final Answer: "The latest developments in AI chips include... [summarized results]"
```

---

## 7. Project Architecture

```
ReAct/
├── agent.py                    # Original simplified agent
├── agent_langchain.py          # Full LangChain agent (recommended)
├── app_gradio.py               # Gradio UI interface
├── app.py                      # Alternative CLI interface
├── config.py                   # Configuration management
├── logger.py                   # Logging with Elasticsearch
├── tools/
│   ├── web_search.py          # Web search implementation
│   └── weather.py             # Weather tool implementation
├── logs/
│   └── agent.log              # Application logs
├── docker-compose.yml          # Docker services (Elasticsearch, Kibana)
├── Dockerfile                  # Container image definition
├── requirements.txt            # Python dependencies
└── .env                        # API keys and secrets
```

---

## 8. Integration with Elasticsearch & Kibana

### Log Management
- **Elasticsearch**: Stores all agent logs and actions
- **Kibana**: Visualizes logs and agent behavior
- **Index**: `react-agent-logs`

### Viewing Logs
1. **Live Terminal**: `docker logs -f react-agent`
2. **Kibana Dashboard**: http://localhost:5601
3. **Local File**: `logs/agent.log`

---

## 9. Conclusion

### Key Learning Outcomes
1. **LLM Integration**: Using OpenAI's ChatGPT as the agent brain
2. **Tool Orchestration**: Creating and managing tools for agent use
3. **ReAct Pattern**: Implementing reasoning + acting loop
4. **Logging & Monitoring**: Setting up enterprise-grade logging with Elasticsearch
5. **Containerization**: Deploying with Docker and Docker Compose

### Potential Extensions
1. **Add Calculator Tool**: For mathematical operations
2. **Add Database Lookup**: Query structured data
3. **Multi-turn Conversation**: Maintain context across queries
4. **Fine-tuned Model**: Use domain-specific LLM
5. **Custom Prompt**: Optimize for specific use cases
6. **Tool Validation**: Verify tool outputs before using them
7. **Cost Optimization**: Track and limit API usage
8. **Caching**: Cache frequent queries and results

### Real-World Applications
- **Customer Support**: Automated agent answering queries with live data
- **Research Assistant**: Gathering information from multiple sources
- **Data Analysis**: Combining calculations with web search
- **Content Creation**: Researching and generating content
- **Decision Making**: Analyzing multiple data sources before recommendations

---

## 10. How to Run

### Using Gradio UI
```bash
docker-compose up
# Navigate to http://localhost:7860
```

### Using CLI
```bash
python app.py
```

### Using LangChain Agent
```python
from agent_langchain import ReActAgentLangChain
from logger import setup_logger

logger = setup_logger()
agent = ReActAgentLangChain(logger)
result = agent.run("What's the weather in Canada?")
print(result["final_answer"])
```

---

**Project Status:** ✅ Complete with full ReAct implementation
**Last Updated:** January 19, 2026
