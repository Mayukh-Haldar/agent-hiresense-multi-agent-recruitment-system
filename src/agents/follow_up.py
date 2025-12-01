# src/agents/follow_up.py

from google.adk.agents import LlmAgent, LoopAgent
from models_config import medium_model, light_model

def get_follow_up_agent():
    """
    Factory function to create a FRESH instance of the FollowUpLoop agent.
    This fixes the 'Event loop is closed' error in Streamlit/Async environments.
    """

    # ---------------------------------------------------------
    # Worker Agent (answers questions)
    # ---------------------------------------------------------
    qa_agent = LlmAgent(
        name="FollowUpQAAgent",
        model=medium_model(),
        instruction=(
            "You answer the user's follow-up question.\n"
            "The full recruiter report is stored in state['final_report'].\n"
            "The user's question is stored in state['user_question'].\n"
            "Answer concisely using ONLY that report."
        ),
        output_key="answer"
    )

    # ---------------------------------------------------------
    # Controller Agent (decides whether to continue)
    # ---------------------------------------------------------
    loop_controller = LlmAgent(
        name="LoopController",
        model=light_model(),
        instruction="""
    You are the loop controller.

    Read state['user_question'].
    If the user says stop, exit, quit, or done, return EXACT JSON:
    {"continue_loop": false}

    Otherwise return:
    {"continue_loop": true}

    STRICT JSON ONLY. No extra text.
    """,
        output_key="loop_control"
    )

    # ---------------------------------------------------------
    # LoopAgent — NEW ADK SIGNATURE
    # ---------------------------------------------------------
    follow_up_agent = LoopAgent(
        name="FollowUpLoop",
        sub_agents=[
            loop_controller,  # first
            qa_agent          # second
        ],
        max_iterations=5
    )
    
    return follow_up_agent