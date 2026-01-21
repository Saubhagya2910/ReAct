import gradio as gr
import logging
import sys
sys.stdout.reconfigure(line_buffering=True)

from agent import ReActAgent
from logger import setup_logger

logger = setup_logger()
agent = ReActAgent(logger)

def run_agent(user_input):
    if not user_input.strip():
        return "Please enter a query."
    response = agent.run(user_input)
    return response

custom_css = """
.app-title { font-size: 24px; font-weight: bold; margin-bottom: 10px; }
.app-subtitle { font-size: 16px; margin-bottom: 20px; }
.panel { padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
"""

with gr.Blocks(title="ReAct AI Agent") as demo:
    gr.HTML("""
        <div class="app-title">🤖 ReAct AI Agent</div>
        <div class="app-subtitle">
            Powered by LangChain with Web Search & Weather Tools
        </div>
    """)

    with gr.Row():
        with gr.Column(scale=2):
            with gr.Column(elem_classes="panel"):
                user_input = gr.Textbox(
                    placeholder="Try: What is the weather in London?",
                    label="Your Question"
                )
                run_btn = gr.Button("Ask the Agent")

        with gr.Column(scale=3):
            with gr.Column(elem_classes="panel"):
                chatbot = gr.Chatbot(
                    label="Agent Response",
                    type="messages",
                    height=500
                )

    run_btn.click(
        fn=lambda msg: [(msg, run_agent(msg))],
        inputs=user_input,
        outputs=chatbot
    )

demo.launch(server_name="0.0.0.0", server_port=7860, share=False, css=custom_css)
