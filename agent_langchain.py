"""
ReAct Agent using LangChain with OpenWeather and Web Search tools.
"""

import os
import re
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain.agents import initialize_agent, AgentType
from langchain_groq import ChatGroq

# Import your tools
from tools.weather import weather_tool
from tools.web_search import web_search_tool

load_dotenv()


class ReActAgentLangChain:
    def __init__(self, logger):
        self.logger = logger

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")

        # Initialize Groq LLM
        self.llm = ChatGroq(
            model="mixtral-8x7b-32768",
            temperature=0.3,
            api_key=api_key
        )

        # Register tools
        self.tools = [weather_tool, web_search_tool]

        # Create agent
        self.agent_executor = self._create_agent()
        self.logger.info("ReAct Agent initialized with Groq")

    def _create_agent(self):
        """Create the ReAct agent with a custom prompt template."""

        tool_names = ", ".join([tool.name for tool in self.tools])
        prompt = PromptTemplate.from_template(
            f"""You are a helpful AI agent that uses reasoning and tools to answer user queries.

Follow this format strictly:
Thought: explain your reasoning
Action: choose one of the available tools [{tool_names}]
Action Input: the input for the tool
Observation: the result from the tool
... (repeat Thought/Action/Observation as needed)
Final Answer: the concise answer to the user's query

Guidelines:
- For simple queries (like capitals or temperatures), give a short, direct answer.
- For complex queries, show reasoning and use tools step by step.
- Never invent tools outside of [{tool_names}].
- Keep the final answer clear and user‑friendly.

User Query: {{input}}
"""
        )

        # Use initialize_agent with REACT_DESCRIPTION
        agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.REACT_DESCRIPTION,
            verbose=True,
            max_iterations=3,
            early_stopping_method="force"
        )
        return agent

    def _is_simple_query(self, user_input: str) -> bool:
        """Check if query is asking for capital or temperature/weather."""
        patterns = [
            r"capital\s+of",
            r"what.*capital",
            r"temperature.*",
            r"what.*temp",
            r"weather.*"
        ]
        return any(re.search(pattern, user_input.lower()) for pattern in patterns)

    def _extract_concise_answer(self, response: str) -> str:
        """Extract concise answer for simple queries."""
        lines = response.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and not any(x in line.lower() for x in ['thought', 'action', 'observation']):
                return line[:100]
        return response[:100]

    def run(self, user_input: str) -> str:
        """Run the ReAct agent on user input."""
        self.logger.info(f"User Query: {user_input}")

        try:
            is_simple = self._is_simple_query(user_input)
            result = self.agent_executor.run(user_input)
            final_answer = result if isinstance(result, str) else str(result)

            if is_simple:
                final_answer = self._extract_concise_answer(final_answer)

            self.logger.info(f"Final Answer: {final_answer}")
            return final_answer

        except Exception as e:
            self.logger.error(f"Agent Error: {str(e)}")
            return f"Error: {str(e)}"
