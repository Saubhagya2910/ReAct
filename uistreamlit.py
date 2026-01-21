import streamlit as st
from agent import ReActAgent
from logger import setup_logger

# Configure page
st.set_page_config(
    page_title="ReAct AI Agent",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #f5f7fa, #e4ebf5);
    }
    .stTextInput input {
        border-radius: 10px;
    }
    .stButton button {
        background: linear-gradient(135deg, #6366f1, #0ea5e9) !important;
        color: white !important;
        border-radius: 10px;
        padding: 10px 20px;
    }
    .stChatMessage {
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🤖 ReAct AI Agent")
st.markdown("**Powered by LangChain** • Multi-turn Interactive Chat with Web Search & Weather Tools")

# Initialize session state
if "agent" not in st.session_state:
    logger = setup_logger()
    st.session_state.agent = ReActAgent(logger)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar for info and reset
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    ### Features:
    - 🌐 **Web Search**: Get latest information
    - 🌡️ **Weather**: Real-time temperature
    - 🏛️ **Knowledge**: Capital cities and facts
    - 🤔 **Smart Clarification**: Asks for details when needed
    - 💬 **Multi-turn Chat**: Maintains conversation context
    """)
    
    if st.button("🔄 Clear Chat History"):
        st.session_state.messages = []
        st.session_state.agent.reset_conversation()
        st.success("Chat cleared!")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("Ask me anything... (e.g., 'What is the capital of UP?', 'Weather in London?')")

if user_input:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Get agent response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.agent.run(user_input)
        
        st.markdown(response)
    
    # Add assistant response to history
    st.session_state.messages.append({"role": "assistant", "content": response})