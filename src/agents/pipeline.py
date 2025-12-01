# src/agents/pipeline.py
# (Final – Updated for Vertex STT + Video Agent Compatibility)

from typing import Optional

from google.adk.agents import (
    LlmAgent,
    SequentialAgent,
    ParallelAgent,
)

# Try to import AgentTool (ADK version differences)
try:
    from google.adk.agents import AgentTool
except ImportError:
    try:
        from google.adk.tools import AgentTool
    except ImportError:
        AgentTool = None
        print("⚠️  AgentTool not available in this ADK version")

# === MODELS ===
from models_config import (
    light_model,
    medium_model,
    heavy_model,
    light_model_no_afc,
    medium_model_no_afc,
    heavy_model_no_afc,
)

# === LOCAL TOOLS ===
from src.tools.standard_tools import (
    save_shortlist,
    extract_audio,
    transcribe_audio,
    pdf_to_text,
)

from src.tools.memory_tools import recruiter_preferences_tool
from src.a2a_skill_client import get_remote_skill_agent

# === HTTP / "OpenAPI" HOLIDAY TOOLS ===
from src.tools.openapi_tools import NAGER_DATE_TOOLS


def get_root_agent():
    """
    Factory function – returns FRESH agent tree every time.
    Prevents Windows streamlit/async loop errors.
    """

    # =====================================================================
    # 1. INPUT PARSING & JOB PARSING
    # =====================================================================

    input_parser_agent = LlmAgent(
        name="InputParserAgent",
        description="Extracts recruiter_id, job, resumes, and optional video path.",
        model=light_model(),
        instruction=(
            "You are an input parser.\n"
            "From the latest message extract exactly:\n"
            "  recruiter_id\n"
            "  job_description\n"
            "  interview_video_path (string or null)\n"
            "  resume_paths (array)\n\n"
            "Return STRICT JSON only. No markdown, no ```json.\n"
            "Example:\n"
            "{\n"
            '  "recruiter_id": "demo",\n'
            '  "job_description": "...",\n'
            '  "interview_video_path": null,\n'
            '  "resume_paths": ["resumes/a.pdf"]\n'
            "}"
        ),
        output_key="parsed_input",
    )

    jd_parser_agent = LlmAgent(
        name="JDParserAgent",
        model=light_model(),
        description="Parses JD into structured format.",
        instruction=(
            "Extract from parsed_input.job_description:\n"
            "  - role_title\n"
            "  - skills\n"
            "  - location\n"
            "  - job_type\n"
            "  - experience_level\n\n"
            "Return STRICT JSON only."
        ),
        output_key="jd_struct",
    )

    preference_agent = LlmAgent(
        name="PreferenceAgent",
        model=light_model_no_afc(),
        tools=[recruiter_preferences_tool],
        description="Fuse JD with recruiter stored preferences.",
        instruction=(
            "Call load_memory with recruiter_id.\n"
            "Merge into jd_struct.\n"
            "Return STRICT JSON only."
        ),
        output_key="jd_with_prefs",
    )

    # =====================================================================
    # 2. RESUME INGESTION
    # =====================================================================

    resume_ingestion_agent = LlmAgent(
        name="ResumeIngestionAgent",
        model=medium_model_no_afc(),
        tools=[pdf_to_text],
        description="Extracts text from resumes.",
        instruction=(
            "For each path in parsed_input.resume_paths, call pdf_to_text.\n"
            "Return STRICT JSON: { \"resumes\": [ {path, text}, ... ] }"
        ),
        output_key="ingested_resumes",
    )

    # =====================================================================
    # 3. SCREENING / SKILLS / VIDEO / A2A
    # =====================================================================

    resume_screening_agent = LlmAgent(
        name="ResumeScreeningAgent",
        model=heavy_model(),
        description="Scores resumes 0–100 and creates shortlist.",
        instruction=(
            "Given jd_with_prefs + ingested_resumes, score each resume.\n"
            "Filter <40.\n"
            "Return STRICT JSON with shortlist + raw scores."
        ),
        output_key="screening_results",
    )

    # Search sub-agent for SkillEvaluationAgent
    search_sub_agent = LlmAgent(
        name="SearchSubAgent",
        description="Small helper agent for tech questions.",
        model=medium_model_no_afc(),
        tools=[],
        instruction="Return plain text (NO JSON).",
        output_key="search_result",
    )

    skill_evaluation_agent = LlmAgent(
        name="SkillEvaluationAgent",
        model=heavy_model_no_afc(),
        tools=[AgentTool(search_sub_agent)],
        description="Creates strengths / gaps / readiness report.",
        instruction=(
            "Use screening shortlist + ingested_resumes + jd_with_prefs.\n"
            "Call SearchSubAgent if needed.\n"
            "Return STRICT JSON."
        ),
        output_key="skill_evaluation",
    )

    # =====================================================================
    # 3A. INTERVIEW VIDEO AGENT (UPDATED FOR VERTEX STT)
    # =====================================================================

    interview_video_agent = LlmAgent(
        name="InterviewVideoReportAgent",
        description="If an interview video is provided, extracts + transcribes audio and summarizes.",
        model=heavy_model_no_afc(),
        tools=[extract_audio, transcribe_audio],
        instruction=(
            "You are an interview video analysis agent.\n\n"
            "Inputs:\n"
            "  - parsed_input.interview_video_path (may be null/empty).\n\n"
            "If no video is provided:\n"
            '  Return this EXACT JSON:\n'
            '  {{\"interview_report\": \"No video provided\"}}\n\n'

            "Else:\n"
            "1. Call extract_audio using:\n"
            '   {{\"video_path\": parsed_input.interview_video_path}}\n\n'
            "2. You will receive {{\"audio_path\": \"...\"}} from the tool.\n"
            "3. Call transcribe_audio using:\n"
            '   {{\"audio_path\": <returned audio_path>}}\n\n'
            "4. Summarize:\n"
            "   - communication\n"
            "   - clarity\n"
            "   - confidence\n"
            "   - transcript_excerpt\n\n"

            "Return STRICT JSON only:\n"
            "{{\n"
            "  \"interview_report\": {{\n"
            "      \"transcript_excerpt\": \"...\",\n"
            "      \"communication\": \"...\",\n"
            "      \"confidence\": \"...\",\n"
            "      \"overall_impression\": \"...\"\n"
            "  }}\n"
            "}}\n\n"

            "DO NOT wrap response in markdown.\n"
            "DO NOT include ```json.\n"
        ),
        output_key="interview_report",
    )

    # =====================================================================
    # 3B. REMOTE A2A SKILL TEST AGENT
    # =====================================================================

    _remote_skill_agent = get_remote_skill_agent()

    if AgentTool and _remote_skill_agent:
        skill_testing_tools = [AgentTool(_remote_skill_agent)]
    else:
        skill_testing_tools = []

    skill_testing_agent = LlmAgent(
        name="SkillTestingAgent",
        model=medium_model_no_afc(),
        tools=skill_testing_tools,
        description="Optional remote A2A classifier.",
        instruction=(
            "If no shortlist or no remote agent: return {\"skill_test_results\": []}.\n"
            "Otherwise call remote agent for each candidate.\n"
            "Return STRICT JSON."
        ),
        output_key="a2a_results",
    )

    # =====================================================================
    # 3C. RELOCATION (OpenAPI Tools)
    # =====================================================================

    relocation_agent = LlmAgent(
        name="RelocationAgent",
        model=medium_model_no_afc(),
        tools=NAGER_DATE_TOOLS,
        description="Uses Nager.Date OpenAPI to plan joining windows.",
        instruction=(
            "If jd_struct.location is not US: return skip JSON.\n"
            "Else call holiday tool, analyse, return STRICT JSON."
        ),
        output_key="relocation_info",
    )

    # =====================================================================
    # 3D. RAG RESUME SUMMARY
    # =====================================================================

    resume_rag_agent = LlmAgent(
        name="ResumeRAGSearchAgent",
        model=medium_model(),
        description="Summaries + key points for each resume.",
        instruction=(
            "Use ingested_resumes.\n"
            "Return STRICT JSON with summary, key_skills, highlights."
        ),
        output_key="resume_rag",
    )

    # =====================================================================
    # 4. FINAL SUMMARY
    # =====================================================================

    summary_agent = LlmAgent(
        name="RecruiterSummaryAgent",
        model=heavy_model(),
        tools=[save_shortlist],
        description="Generate recruiter-friendly final report.",
        instruction=(
            "Combine:\n"
            "  jd_struct\n  jd_with_prefs\n"
            "  screening_results\n  skill_evaluation\n"
            "  interview_report\n  a2a_results\n"
            "  relocation_info\n  resume_rag\n\n"
            "Save shortlist using save_shortlist tool.\n\n"
            "Return STRICT JSON:\n"
            "{ \"final_report\": \"markdown...\", \"final_shortlist\": [...] }"
        ),
        output_key="summary_output",
    )

    # =====================================================================
    # 5. PARALLEL STAGE
    # =====================================================================

    evaluation_stage = ParallelAgent(
        name="ParallelEvaluationStage",
        description="Runs all evaluation agents concurrently.",
        sub_agents=[
            resume_screening_agent,
            skill_evaluation_agent,
            interview_video_agent,     # <-- Updated, Vertex STT enabled
            skill_testing_agent,
            relocation_agent,
            resume_rag_agent,
        ],
    )

    # =====================================================================
    # 6. ROOT PIPELINE
    # =====================================================================

    root_agent = SequentialAgent(
        name="RecruitmentOrchestrator",
        description="Entire end-to-end recruitment flow.",
        sub_agents=[
            input_parser_agent,
            jd_parser_agent,
            preference_agent,
            resume_ingestion_agent,
            evaluation_stage,
            summary_agent,
        ],
    )

    return root_agent
