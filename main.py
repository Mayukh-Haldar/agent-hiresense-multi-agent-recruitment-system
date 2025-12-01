# main.py (CLI VERSION - PRETTY & VIDEO READY)

import os
import sys
import json
import asyncio
import logging

# ------------------------------------------------------------
# 1. SILENCE NOISE IMMEDIATELY
# ------------------------------------------------------------
logging.getLogger().setLevel(logging.ERROR)
os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "3"

from dotenv import load_dotenv
from google.cloud import aiplatform
from opentelemetry import trace

from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai.types import Content, Part

# Pipeline Factory
from src.agents.pipeline import get_root_agent
from src.tools.memory_tools import memory_service

# Artifacts
from utils.pdf_export import export_report_to_pdf
from utils.save_json import save_shortlist_json

# Observability (we keep it but logs are silenced)
from observability import setup_observability

# Pretty CLI UI
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.json import JSON

console = Console()

# ------------------------------------------------------------
# WINDOWS ASYNC FIX
# ------------------------------------------------------------
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# ------------------------------------------------------------
# Load ENV + Setup VertexAI
# ------------------------------------------------------------
APP_NAME = "AgentHireSense"
load_dotenv()
setup_observability(APP_NAME)

try:
    aiplatform.init(
        project=os.environ.get("GCP_PROJECT_ID"),
        location=os.environ.get("GCP_LOCATION"),
    )
except Exception:
    pass  # keep clean UI


# =====================================================================
# RUN PIPELINE
# =====================================================================
def run_pipeline():

    console.clear()
    console.rule("[bold blue]AgentHireSense Pipeline (Video Analysis Enabled)[/bold blue]")

    # 1. Persistent DB
    db_url = "sqlite+aiosqlite:///local_sessions.db"
    session_service = DatabaseSessionService(db_url=db_url)

    # 2. Fresh Runner (Factory Pattern)
    runner = Runner(
        app_name=APP_NAME,
        agent=get_root_agent(),
        session_service=session_service,
        memory_service=memory_service,
    )

    # =================================================================
    # 3. USER INPUT (EDIT YOUR VIDEO PATH HERE)
    # =================================================================

    interview_video_path = r"interviews/interview_demo.mp4"   # <--- YOUR VIDEO FILE

    job_description = "We are hiring for a Machine Learning Intern position in the US."
    recruiter_id = "demo_recruiter_1"

    resume_paths = [
        r"resumes/Mayukh_Haldar_Resume.pdf",
        r"resumes/Soumyaraj_Bag_Resume__Copy_.pdf",
        r"resumes/Dibakar_Banerjee_Resume.pdf",
        r"resumes/Riya_Bhatiya_Resume_09-08-2022-19-26-53.pdf",
    ]

    user_input_text = f"""
Recruiter id: {recruiter_id}
Job Description: {job_description}
Interview Video Path: {interview_video_path}
Resume paths: {", ".join(resume_paths)}
"""

    # Display info
    console.print(f"[bold]Job Description:[/bold] {job_description}")
    console.print(f"[bold]Interview Video File:[/bold] {interview_video_path}")
    console.print(f"[bold]Resumes Loaded:[/bold] {len(resume_paths)}\n")

    # =================================================================
    # 4. CREATE SESSION
    # =================================================================

    try:
        session = asyncio.run(
            session_service.create_session(
                app_name=APP_NAME,
                user_id="cli_user"
            )
        )

        session_id = session.id
        console.print(f"✅ [green]Session Created:[/green] [cyan]{session_id}[/cyan]")
        console.print("[dim](Use this ID to resume in main_interactive.py)[/dim]\n")

        # =================================================================
        # 5. RUN PIPELINE
        # =================================================================

        msg_obj = Content(role="user", parts=[Part(text=user_input_text)])

        with console.status("[bold yellow]Processing pipeline...", spinner="dots") as status:

            gen = runner.run(
                user_id=session.user_id,
                session_id=session_id,
                new_message=msg_obj
            )

            step_count = 0
            for step in gen:
                step_count += 1
                agent_name = getattr(step, "agent_name", "Unknown")
                status.update(f"[bold yellow]Step {step_count}: {agent_name}[/bold yellow]")

        console.print(f"\n[bold green]✔ Pipeline Completed ({step_count} steps)[/bold green]\n")

        # =================================================================
        # 6. GET FINAL STATE
        # =================================================================

        final_session = asyncio.run(
            session_service.get_session(
                app_name=APP_NAME,
                user_id="cli_user",
                session_id=session_id
            )
        )

        final_report = None
        final_shortlist = None

        if final_session and final_session.state:

            state = final_session.state
            summary = state.get("summary_output", {})

            if isinstance(summary, dict):
                final_report = summary.get("final_report")
                final_shortlist = summary.get("final_shortlist")

            elif isinstance(summary, str):
                # Clean potential code-blocks
                cleaned = summary.replace("```json", "").replace("```", "").strip()
                try:
                    parsed = json.loads(cleaned)
                    final_report = parsed.get("final_report")
                    final_shortlist = parsed.get("final_shortlist")
                except:
                    final_report = summary

        # =================================================================
        # 7. SAVE MEMORY
        # =================================================================
        try:
            if hasattr(memory_service, "add_session_to_memory_sync"):
                memory_service.add_session_to_memory_sync(final_session)
            else:
                asyncio.run(memory_service.add_session_to_memory(final_session))
        except:
            pass

        # =================================================================
        # 8. SHOW FINAL REPORT
        # =================================================================
        if final_report:
            console.rule("[bold green]FINAL RECRUITER REPORT[/bold green]")
            console.print(Markdown(final_report))

            pdf_path = export_report_to_pdf(final_report)
            if pdf_path:
                console.print(f"\n📄 Report PDF saved at: [cyan]{pdf_path}[/cyan]")

        else:
            console.print("[bold red]❌ No Final Report Returned[/bold red]")

        # =================================================================
        # 9. SHOW SHORTLIST
        # =================================================================
        if final_shortlist:
            console.rule("[bold yellow]FINAL SHORTLIST[/bold yellow]")
            console.print(Panel(JSON.from_data(final_shortlist), title="Shortlisted Candidates"))

            p = save_shortlist_json(final_shortlist)
            console.print(f"\n📋 JSON saved at: [cyan]{p}[/cyan]")

    except Exception as e:
        console.print(f"\n[bold red]❌ Fatal Pipeline Error:[/bold red] {e}")
        import traceback
        traceback.print_exc()


# =====================================================================
# ENTRYPOINT
# =====================================================================
if __name__ == "__main__":
    try:
        run_pipeline()
    finally:
        tp = trace.get_tracer_provider()
        if hasattr(tp, "shutdown"):
            tp.shutdown()
