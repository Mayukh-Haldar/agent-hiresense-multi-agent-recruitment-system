# 🧠 **AgentHireSense – AI-Powered Multi-Agent Recruitment Platform**

### *A complete LLM-driven hiring workflow powered by Google ADK, Gemini 2.5, Tool Calling, A2A Protocol, OpenAPI Tools, Persistent Memory & Multi-Agent Architecture.*

---

## 🚀 **1. Overview (The Pitch)**

Recruiting engineers today involves manually reading resumes, screening technical skills, reviewing interview videos, checking relocation feasibility, and compiling structured reports. This workflow is repetitive, slow, error-prone, and inconsistent.

**AgentHireSense** automates this entire hiring pipeline using a **multi-agent orchestration system** powered by:

* Gemini 2.5 LLMs
* Google ADK agent framework
* Tool-based actions
* OpenAPI integrations
* Google Cloud Speech-to-Text
* Agent-to-Agent (A2A) communication
* SQLite-based persistent memory
* Parallel evaluation

The result is a **production-ready recruitment intelligence system** that transforms raw recruiter inputs into:

✔️ Parsed job description
✔️ Resume insights + scoring
✔️ Skill verification using web search
✔️ Cloud-based video interview analysis
✔️ Relocation/holiday insights
✔️ Final recruiter Markdown report
✔️ JSON shortlist
✔️ Follow-up interactive Q&A

---

# 🧩 **2. Core Concepts & Value**

### ✔️ **Multi-Agent Architecture**

Uses Sequential, Parallel, and Loop Agents to map real recruiter workflows.

### ✔️ **Tool-Centered LLM Reasoning**

LLMs do not hallucinate data — they call tools for factual extraction:

* PDF text extraction
* FFmpeg audio extraction
* Google Cloud STT transcription
* Google Search
* OpenAPI holiday APIs
* SQLite persistent memory

### ✔️ **A2A Protocol**

Supports connecting to an external skill-testing agent.

### ✔️ **Persistent Memory (SQLite)**

Stores recruiter preferences and past sessions reliably across runs.

### ✔️ **Observability**

Includes logging, tracing, and optional Cloud Trace export.

### ✔️ **Deployment Ready**

PDF reports, JSON shortlist, and Spanner-backed sessions.

---

# 🏗️ **3. System Architecture**

```
                          ┌────────────────────────────────┐
                          │         Recruiter Input         │
                          │ JD + Resume(s) + Video Path     │
                          └────────────────────────────────┘
                                       │
                                       ▼
                       ┌───────────────────────────────────┐
                       │       Sequential Root Agent       │
                       └───────────────────────────────────┘
                                       │
                                       ▼
            ┌───────────────┬──────────────┬────────────────────┬──────────────┐
            │               │              │                    │              │
            ▼               ▼              ▼                    ▼              ▼
  InputParserAgent   JDParserAgent   PreferenceAgent   ResumeIngestionAgent   …
                                       │
                                       ▼
                          ┌──────────────────────────┐
                          │  Parallel Evaluation      │
                          └──────────────────────────┘
            ┌──────────────┬──────────────┬──────────────┬─────────────┬────────────┬──────────┐
            │              │              │              │             │            │          │
            ▼              ▼              ▼              ▼             ▼            ▼          ▼
  ResumeScreening  SkillEval  Video-STT Agent  A2A Skill Test  HolidayAgent  ResumeRAG   …

                                       │
                                       ▼
                          ┌──────────────────────────┐
                          │     SummaryAgent          │
                          │ saves shortlist + report  │
                          └──────────────────────────┘
                                       │
                                       ▼
             ┌───────────────────────────────┬──────────────────────────────┐
             │                               │                              │
             ▼                               ▼                              ▼
      Markdown Report                 JSON Shortlist                   PDF Export
```

---

# 🔧 **4. Key Features**

### 🔥 Fully Automated Recruitment Workflow

From raw text → structured recruiter-ready output.

### 📝 Resume Intelligence

* PDF extraction (pdfminer)
* LLM summarization + skill mapping
* Fit scoring

### 🎥 Video Interview Analysis (Cloud STT)

Uses:

* FFmpeg to extract audio
* **Google Cloud Speech-to-Text** for accurate transcription
* Gemini for behavioral + technical analysis

### 🌐 Skill Evaluation via Web Search

* Uses Google Search tool for real-time verification

### 🌍 Relocation & Holiday Insights

* OpenAPI Holiday API → integrated via generated toolset

### 🤝 A2A Protocol for Skill Testing

Connects to remote skill evaluators on demand.

### 🧠 Persistent Memory (SQLite)

Stores recruiter preferences across runs:

* Preferred skills
* Minimum experience
* Domain preferences
* Past decisions

### 💬 Follow-Up Q&A

Interactive loop agent answers questions about the final report.

---

# 🔌 **5. Agents & Tools Breakdown**

## **Sequential Agents**

| Agent                | Purpose                                    |
| -------------------- | ------------------------------------------ |
| InputParserAgent     | Parse recruiter input into structured JSON |
| JDParserAgent        | Extract job role requirements              |
| PreferenceAgent      | Merge recruiter memory (SQLite) with JD    |
| ResumeIngestionAgent | Use `pdf_to_text()` for all resumes        |
| SummaryAgent         | Save shortlist + generate Markdown report  |

---

## **Parallel Evaluation Agents**

| Agent                     | Purpose                                       |
| ------------------------- | --------------------------------------------- |
| ResumeScreeningAgent      | Fit scoring with Gemini Pro                   |
| SkillEvaluationAgent      | Google Search tool-enabled skill verification |
| InterviewVideoReportAgent | FFmpeg + **Google Cloud STT** transcription   |
| SkillTestingAgent         | A2A remote agent tool                         |
| RelocationAgent           | OpenAPI holiday info                          |
| ResumeRAGSearchAgent      | Key-point resume summaries                    |

---

## **Tooling Layer**

| Tool                  | Function                                 |
| --------------------- | ---------------------------------------- |
| `pdf_to_text()`       | PDF text extraction                      |
| `extract_audio()`     | FFmpeg audio extraction                  |
| `transcribe_audio()`  | **Google Cloud Speech-to-Text**          |
| `save_shortlist()`    | Persist shortlist to JSON                |
| SQLiteMemoryService   | Persistent recruiter memory              |
| `load_memory`         | Query recruiter preferences              |
| `google_search`       | Web search tool                          |
| OpenAPI Holiday Tools | Country holidays for relocation insights |

---

# ⚙️ **6. Setup Instructions**

### Prerequisites

* Python 3.10+
* wkhtmltopdf
* FFmpeg
* Google Cloud Project with:

  * Vertex AI
  * Speech-to-Text API
* (Optional) Spanner enabled for interactive sessions

---

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Environment Variables

Create `.env`:

```
# ================================
# Google Cloud / Vertex AI Settings
# ================================

# Use Vertex AI for Gemini models
GOOGLE_GENAI_USE_VERTEXAI=1

# Your GCP Project ID
GCP_PROJECT_ID="your-gcp-project-id"

# The region for Vertex AI (recommended: us-central1 or asia-south1)
GCP_LOCATION="your-preferred-region"

# ================================
# Google Cloud Speech-to-Text
# ================================
# Speech recognizer ID:
# You can use **any** recognizer ID here — "defaultrec" works for basic setups,
# but you may also specify custom recognizers you created in:
# Google Cloud Console → Speech-to-Text → Recognizers
SPEECH_RECOGNIZER_ID="defaultrec"



# ================================
# A2A Remote Agent (Optional)
# ================================
# URL of remote skill-assessment agent implementing A2A protocol
SKILL_AGENT_BASE_URL=""

```

---

### Run the Pipeline

```bash
python main.py
```

Outputs:

* `reports/recruiter_report_<timestamp>.pdf`
* `ats/shortlists/shortlist_<timestamp>.json`

---

### Interactive Pause/Resume Execution

```bash
python main_interactive.py
```


---

# 📦 **7. Project Structure**

```
RECRUITMENT-AGENT/
│
├── ats/                        # Auto-generated ATS shortlists (JSON)
│   └── shortlists/
│
├── deployment/                 # Deployment utilities (optional)
│   └── deploy.py
│
├── evaluation/                 # Internal evaluation scripts
│   ├── quick_eval.py
│   └── test_config.json
│
├── interviews/                 # Video/audio inputs for interview analysis
│   ├── interview_demo.mp4
│   └── interview_demo.wav
│
├── reports/                    # Generated recruiter PDF reports
├── reports_md/                 # Markdown versions of reports
│
├── resumes/                    # User-provided resume PDFs
│
├── src/
│   ├── agents/
│   │   ├── pipeline.py         # Main multi-agent pipeline
│   │   └── follow_up.py        # Loop agent for Q&A
│   │
│   ├── tools/
│   │   ├── standard_tools.py   # PDF, audio extraction, STT, shortlist save
│   │   ├── openapi_tools.py    # Holiday API toolset
│   │   ├── memory_tools.py     # SQLite persistent memory
│   │   └── a2a_skill_client.py # Remote A2A service client
│   │
│   ├── utils/
│   │   ├── pdf_export.py       # Markdown → PDF exporter
│   │   ├── pretty_print.py     # Terminal printing (Rich)
│   │   └── save_json.py
│   │
│   └── models_config.py        # Gemini 2.5 model configuration
│
├── main.py                     # Standard pipeline runner
├── main_interactive.py         # Interactive (pause/resume) runner
│
├── requirements.txt            # Environment dependencies
├── .env.example                # Template for environment variables
├── README.md                   # Main project documentation
└── WRITEUP.md                  # Kaggle competition writeup

```

---

# 🧪 **8. Reproducibility**

* Deterministic JSON output
* AFC disabled for certain agents
* Strict tool schemas
* Persistent SQLite memory
* Retry logic for Gemini
* Parallel tasks executed deterministically

---

# 📹 **9. Notes for Video Submission**

Your 3-minute demo should include:

1. **Problem + why agents**
2. Architecture diagram
3. Tools used (PDF, FFmpeg, Cloud STT, Google Search, OpenAPI, SQLite memory)
4. Demo: input → report → PDF → JSON
5. Build summary

---

# ⚠️ **10. Limitations**

* Requires network access for Speech-to-Text and Google Search
* Large PDFs/videos may increase runtime
* A2A agent availability depends on remote host
* wkhtmltopdf must be installed
* Spanner session persistence may incur cost

---

# 🛠️ **11. Future Enhancements**

* Coding evaluation agent (unit-test-based)
* ATS API integration (Workday/Greenhouse)
* Analytics dashboard
* Multilingual resume support
* Custom embeddings for resume RAG
* Cloud identity/user management for recruiters

---

# 🎉 **12. Conclusion**

**AgentHireSense** is a robust, enterprise-ready multi-agent hiring intelligence platform demonstrating the full power of:

* Multi-agent orchestration
* Tool calling
* Cloud STT + FFmpeg
* OpenAPI integration
* Persistent SQLite memory
* A2A protocol
* Observability
* Deployment readiness

It transforms recruitment into a fast, explainable, AI-driven workflow suitable for real-world enterprise applications.

---