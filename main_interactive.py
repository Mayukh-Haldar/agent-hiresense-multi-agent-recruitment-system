# main_interactive.py (CLI VERSION - PRETTY, FIXED & VIDEO READY)

import os
import sys
import asyncio
import logging

# --------------------------------------------------------
#  SILENCE LOGS AND NOISE
# --------------------------------------------------------
logging.getLogger().setLevel(logging.ERROR)
os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "3"

from dotenv import load_dotenv
from google.cloud import aiplatform

from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai.types import Content, Part

# === Import Agent Factories ===
from src.agents.pipeline import get_root_agent
from src.agents.follow_up import get_follow_up_agent

from src.tools.memory_tools import memory_service
from observability import setup_observability

# === Rich UI ===
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt

console = Console()

# === Windows Async Fix ===
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

APP_NAME = "AgentHireSense-Interactive"

# --------------------------------------------------------
# ENV + Vertex AI Init
# --------------------------------------------------------
load_dotenv()
setup_observability(APP_NAME)

try:
    aiplatform.init(
        project=os.environ.get("GCP_PROJECT_ID"),
        location=os.environ.get("GCP_LOCATION")
    )
except Exception:
    # Keep UI clean; observability handles detailed logging if enabled
    pass


# --------------------------------------------------------
# SETUP PERSISTENT DATABASE
# --------------------------------------------------------
db_url = "sqlite+aiosqlite:///local_sessions.db"
session_service = DatabaseSessionService(db_url=db_url)


# ========================================================
#  INTERACTIVE RUNNER
# ========================================================
def run_interactive_session():

    console.clear()
    console.rule("[bold blue]AgentHireSense Interactive Session[/bold blue]")

    session_id = Prompt.ask(
        "\n[bold yellow]Enter Session ID to resume[/bold yellow] (or press Enter for NEW)"
    )

    # We'll keep a handle to the active session as `sess`
    sess = None

    # -----------------------------------------------------
    # NEW SESSION
    # -----------------------------------------------------
    if not session_id.strip():
        console.print("\n[bold green]🧠 Starting Initial Recruitment Pipeline...[/bold green]")

        # -------------------------------
        # INPUTS (Video + Resumes + JD)
        # -------------------------------
        job_description = "We are hiring for a Machine Learning Intern in the US."
        interview_video_path = r"interviews/interview_demo.mp4"  # <--- VIDEO PATH HERE

        resume_paths = [
            r"resumes/Mayukh_Haldar_Resume.pdf",
            r"resumes/Soumyaraj_Bag_Resume__Copy_.pdf",
            r"resumes/Dibakar_Banerjee_Resume.pdf",
        ]

        console.print(f"[bold]Job Description:[/bold] {job_description}")
        console.print(f"[bold]Interview Video:[/bold] {interview_video_path}")
        console.print(f"[bold]Resumes:[/bold] {len(resume_paths)} files\n")

        # Payload sent into pipeline (matches InputParserAgent expectations)
        user_input_text = (
            "Recruiter id: demo\n"
            f"Job Description: {job_description}\n"
            f"Interview Video Path: {interview_video_path}\n"
            f"Resume paths: {', '.join(resume_paths)}"
        )

        # -------------------------------
        # Create Session
        # -------------------------------
        with console.status("[cyan]Creating session...", spinner="dots"):
            session = asyncio.run(
                session_service.create_session(
                    app_name=APP_NAME,
                    user_id="cli_user"
                )
            )
        session_id = session.id
        sess = session  # <-- keep reference for follow-up loop

        console.print(f"🔧 Session Created: [cyan]{session_id}[/cyan]\n")

        # -------------------------------
        # Fresh Pipeline Runner
        # -------------------------------
        pipeline_runner = Runner(
            app_name=APP_NAME,
            agent=get_root_agent(),  # fresh root agent
            session_service=session_service,
            memory_service=memory_service,
        )

        # -------------------------------
        # Run Pipeline
        # -------------------------------
        msg_obj = Content(role="user", parts=[Part(text=user_input_text)])

        with console.status(
            "[bold green]Analyzing resumes, interview video and skills...[/bold green]",
            spinner="dots",
        ) as status:
            gen = pipeline_runner.run(
                user_id="cli_user",
                session_id=session_id,
                new_message=msg_obj,
            )
            for step in gen:
                agent_name = getattr(step, "agent_name", "Agent")
                status.update(f"[yellow]Running: {agent_name}[/yellow]")

        # -------------------------------
        # Fetch Final State
        # -------------------------------
        final_session = asyncio.run(
            session_service.get_session(
                app_name=APP_NAME,
                user_id="cli_user",
                session_id=session_id,
            )
        )

        # -------------------------------
        # Extract Report
        # -------------------------------
        final_report = "No report produced."

        if final_session and final_session.state:
            summary = final_session.state.get("summary_output", {})
            if isinstance(summary, dict):
                final_report = summary.get("final_report", "No report produced.")
            elif isinstance(summary, str):
                final_report = summary

        console.rule("[bold]INITIAL RECRUITMENT REPORT[/bold]")
        console.print(Markdown(final_report))
        console.print()

        # Save to memory
        try:
            if hasattr(memory_service, "add_session_to_memory_sync"):
                memory_service.add_session_to_memory_sync(final_session)
            else:
                asyncio.run(memory_service.add_session_to_memory(final_session))
        except Exception:
            pass

    # -----------------------------------------------------
    # RESUME SESSION
    # -----------------------------------------------------
    else:
        with console.status(
            f"[cyan]Searching for session {session_id}...[/cyan]",
            spinner="dots",
        ):
            # Try cli_user first
            sess = asyncio.run(
                session_service.get_session(
                    app_name=APP_NAME,
                    user_id="cli_user",
                    session_id=session_id,
                )
            )

            # Fallback to streamlit_user
            if not sess:
                sess = asyncio.run(
                    session_service.get_session(
                        app_name=APP_NAME,
                        user_id="streamlit_user",
                        session_id=session_id,
                    )
                )

        if sess:
            console.print(f"[green]Session Resumed[/green] (User: {sess.user_id})")
        else:
            console.print(f"[red]❌ Session {session_id} not found.[/red]")
            return

    # =====================================================
    #  FOLLOW-UP Q&A CHAT LOOP
    # =====================================================
    console.rule("[bold blue]Follow-up Questions[/bold blue]")
    console.print(
        "[dim]Ask anything about resumes, skills, or the interview video analysis![/dim]\n"
    )

    while True:
        user_q = Prompt.ask("[cyan]Your question[/cyan]")
        if user_q.lower() in ["exit", "quit", "stop", "done"]:
            break

        # Fresh follow-up agent for each question
        follow_runner = Runner(
            app_name=APP_NAME,
            agent=get_follow_up_agent(),  # fresh follow-up agent
            session_service=session_service,
            memory_service=memory_service,
        )

        msg = Content(role="user", parts=[Part(text=user_q)])

        with console.status("[yellow]Thinking...", spinner="dots"):
            gen = follow_runner.run(
                user_id=sess.user_id,
                session_id=session_id,
                new_message=msg,
            )
            for _ in gen:
                pass

        updated = asyncio.run(
            session_service.get_session(
                app_name=APP_NAME,
                user_id=sess.user_id,
                session_id=session_id,
            )
        )

        answer = updated.state.get("answer", "No response.")
        loop_data = updated.state.get("loop_control", {})
        loop_flag = loop_data.get("continue_loop", True)

        console.print(Panel(Markdown(answer), border_style="green"))
        console.print()

        if not loop_flag:
            console.print("[red]Conversation ended by agent.[/red]")
            break


# =====================================================
# ENTRY
# =====================================================
if __name__ == "__main__":
    try:
        run_interactive_session()
    except KeyboardInterrupt:
        console.print("\n\n[bold red]👋 Exiting...[/bold red]")
