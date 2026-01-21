from agent_langchain import ReActAgentLangChain

class ReActAgent:
    """Wrapper for the LangChain ReAct Agent"""

    def __init__(self, logger):
        self.agent = ReActAgentLangChain(logger)
        self.logger = logger

    def run(self, user_input: str) -> str:
        """Run the agent and return response"""
        return self.agent.run(user_input)