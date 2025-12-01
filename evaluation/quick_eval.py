import os, sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)



import json
import asyncio
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part
from src.agents.pipeline import root_agent
from src.tools.memory_tools import memory_service
from dotenv import load_dotenv
from google.cloud import aiplatform
# Load .env file
load_dotenv()

# Initialize Vertex AI (MUST DO THIS)
aiplatform.init(
    project=os.environ.get("GCP_PROJECT_ID"),
    location=os.environ.get("GCP_LOCATION")
)


def extract_final_report_and_shortlist(final_step, session_service, session_id):
    """
    Reproduces main.py's logic for extracting the final_report and shortlist.
    """
    final_session = None
    output = None

    # Prefer final_step.session
    if hasattr(final_step, "session") and final_step.session:
        final_session = final_step.session

    # Fallback
    if not final_session:
        try:
            final_session = session_service.get_session_sync(
                app_name="EvalApp",
                user_id="eval_user",
                session_id=session_id
            )
        except:
            final_session = None

    if not final_session:
        return None, None

    state = final_session.state or {}

    # The summary_agent stores everything under "summary_output"
    summary = state.get("summary_output")

    final_report = None
    final_shortlist = None

    if isinstance(summary, dict):
        final_report = summary.get("final_report")
        final_shortlist = summary.get("final_shortlist")

    elif isinstance(summary, str):
        try:
            parsed = json.loads(summary)
            final_report = parsed.get("final_report")
            final_shortlist = parsed.get("final_shortlist")
        except:
            pass

    return final_report, final_shortlist



def quick_eval():
    print("\n=== Running Evaluation ===\n")

    # Create session service
    session_service = InMemorySessionService()

    # Runner same as main.py
    runner = Runner(
        app_name="EvalApp",
        agent=root_agent,
        session_service=session_service,
        memory_service=memory_service
    )

    # Test input
    job_description = "We are hiring a Senior ML Engineer with 5+ years experience in Python, ML, and MLOps."
    resume_paths = [r"resumes/Mayukh_Haldar_Resume.pdf"]

    user_text = f"""
Job Description: {job_description}
Resume paths: {", ".join(resume_paths)}
"""

    # Create session
    session = session_service.create_session_sync(
        app_name="EvalApp",
        user_id="eval_user"
    )
    session_id = session.id
    print(f"Created session: {session_id}")

    message = Content(role="user", parts=[Part(text=user_text)])

    # Run pipeline generator
    gen = runner.run(
        user_id="eval_user",
        session_id=session_id,
        new_message=message
    )

    final_step = None
    for step in gen:
        final_step = step

    if not final_step:
        print("❌ ERROR: No steps executed")
        return

    # Extract final report and shortlist exactly like main.py
    final_report, final_shortlist = extract_final_report_and_shortlist(
        final_step,
        session_service,
        session_id
    )

    # Load criteria
    with open("evaluation/test_config.json", "r") as f:
        criteria = json.load(f)

    checks = {}

    # Section checks
    for section in criteria["criteria"]["response_contains_sections"]:
        checks[f"has_{section.replace(' ', '_').lower()}"] = (
            final_report and section in final_report
        )

    # Optional JSON block check
    if criteria["criteria"].get("require_json_block", False):
        checks["has_json_block"] = (
            final_report
            and "```json" in final_report
            and "final_shortlist" in final_report
        )

    print("\n===== QUICK EVAL RESULTS =====")
    print(json.dumps(checks, indent=2))

    passed = all(checks.values())
    print("\nOVERALL:", "✅ PASS" if passed else "❌ FAIL")

    # Diagnostic
    if not passed:
        print("\n❗ Failed Sections:")
        for key, val in checks.items():
            if not val:
                print(" -", key)

    print("\nDone.\n")


if __name__ == "__main__":
    quick_eval()
