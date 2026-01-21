from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import Tool

# Initialize DuckDuckGo search
search = DuckDuckGoSearchRun()

# Wrap it as a LangChain Tool
web_search_tool = Tool(
    name="WebSearch",
    func=lambda query: search.run(query),
    description="Search the web using DuckDuckGo for up-to-date information."
)
