# 🧠 AgentHireSense – A Multi-Agent Recruitment Intelligence System

### *End-to-end automation of enterprise hiring using Google ADK, Gemini 2.5, Tool Calling, A2A Protocol, and Multi-Agent Orchestration.*

---

## 📌 1. Introduction

Hiring is one of the most important and time-consuming workflows inside any enterprise. Recruiters must parse job descriptions, read through multiple resumes, validate technical skills, analyze interview videos, check relocation feasibility, and finally write reports—all while switching across PDFs, HR portals, search engines, spreadsheets, and video platforms.

This process is **slow, inconsistent, repetitive, and prone to human bias**.

**AgentHireSense** solves this problem by automating the entire recruitment pipeline using a **multi-agent system built with the Google Agent Developer Kit (ADK)** combined with **Gemini 2.5 LLMs**, **tool calling**, **OpenAPI integrations**, **A2A (Agent-to-Agent) protocol**, **long-term memory**, and **parallelized execution**.

The result?
A fully intelligent hiring assistant that transforms raw recruiter inputs into a structured, explainable, enterprise-ready evaluation pack.

---

## 📌 2. What AgentHireSense Does (In One Sentence)

**It reads job descriptions, ingests and analyzes resumes, validates skills via search and A2A agents, analyzes interview videos, checks relocation feasibility, and generates a final recruiter report + JSON shortlist—fully automatically.**

---

## 📌 3. Motivation

Most companies spend hours manually screening candidates. Even AI-assisted workflows often rely on single-shot prompts or hallucination-prone summarization.

AgentHireSense was built to demonstrate how **agents + tools + memory** can cooperate like a real HR team, improving reliability, speed, and explainability of hiring decisions.
It showcases the real enterprise impact of multi-agent systems.

---

# 🚀 4. System Overview

AgentHireSense takes the following inputs:

* Recruiter ID
* Job Description
* One or multiple resume PDFs
* (Optional) Interview video file

And outputs:

* ✔️ A structured, high-quality **Markdown recruiter report**
* ✔️ A downloadable **PDF** of that report
* ✔️ A machine-consumable **JSON shortlist**
* ✔️ Summaries and analysis of each resume
* ✔️ Skill evaluations
* ✔️ A transcription + analysis of interview video
* ✔️ Holiday/relocation insights using OpenAPI
* ✔️ A memory-enhanced evaluation based on recruiter preferences
* ✔️ An interactive Q&A loop to ask follow-up questions
* ✔️ Persistent recruiter preference memory stored using SQLite


---

# 🧩 5. Architecture (Multi-Agent System)

## 🔷 **Sequential Workflow**

A `SequentialAgent` orchestrates the entire pipeline:

1. **InputParserAgent**
2. **JDParserAgent**
3. **PreferenceAgent**
4. **ResumeIngestionAgent**
5. **ParallelEvaluationStage**
6. **SummaryAgent**

This guarantees clarity and reproducibility.

---

## 🔷 **Parallel Evaluation Stage**

A `ParallelAgent` executes multiple complex evaluations at the same time:

* **ResumeScreeningAgent** – Screens candidates using LLM reasoning
* **SkillEvaluationAgent** – Uses Google Search tool for niche tech skills
* **InterviewVideoReportAgent** – FFmpeg-based audio extraction + transcription via **Google Cloud Speech-to-Text**, followed by LLM-powered interview analysis.
* **SkillTestingAgent (A2A)** – Queries external skill-test agents
* **RelocationAgent** – Fetches holiday/relocation context using OpenAPI
* **ResumeRAGSearchAgent** – Creates key-point summaries for each resume

This reduces execution time and mirrors how real HR teams work in parallel.

---

# 🔧 6. Tooling Layer (Key Part of the Project)

AgentHireSense uses extensive **function calling tools** to ensure results are grounded in real data rather than hallucinations:

### **📄 PDF Tools**

* `pdf_to_text()` extracts resume text
* Ensures resume ingestion is deterministic

### **🎥 Video Tools**

* `extract_audio()` via FFmpeg  
* `transcribe_audio()` using **Google Cloud Speech-to-Text (GCP STT)**  

This allows the system to analyze real interview videos using a cloud-grade, production-quality speech recognition engine instead of local models.


### **🔍 Search Tools**

* `google_search` tool for skill validation
* Gives evidence-based insights (e.g., “Does candidate know Kafka?”)

### **🌍 OpenAPI Tools**

* Holiday/relocation insights via `OpenAPIToolset`
* Integrated using automatic spec fetching

### **🧠 Memory Tools**

* InMemoryMemoryService stores recruiter preferences
* PreferenceAgent merges memory with JD requirements

### **📦 ATS Tools**

* `save_shortlist()` saves shortlist as a JSON file
* `export_report_to_pdf()` converts Markdown to PDF for enterprise use

Tool use is central to the project's correctness.

---

# 🤝 7. A2A Protocol (Agent-to-Agent Communication)

The system can connect to a remote skill-evaluation agent (if available).
This demonstrates the **A2A Protocol**, where an agent can call another agent to evaluate coding or domain skills.

This makes the pipeline **modular and extensible**, aligning with enterprise agent ecosystems.

---

# 🧠 8. Long-Term Memory (Persistent Memory Using SQLite)

AgentHireSense uses a **custom SQLite-backed PersistentMemoryService** to store recruiter preferences and past session summaries.  
This replaces the default `InMemoryMemoryService` to ensure that memory persists reliably across multiple runs, restarts, and interactive sessions.

What is stored?

* Past recruiter sessions
* Role preferences (skills, experience expectations)
* Behavior-ready metadata for merging with new job descriptions
* Historical hiring decisions

Why SQLite?

* More durable than pickle files  
* Corruption-resistant  
* Queryable  
* Works across Kaggle notebook restarts  
* Enables the agent to behave like a long-term enterprise assistant  

The **PreferenceAgent** automatically merges this stored memory with the freshly parsed job description, creating personalized screening behavior for each recruiter.


---

# 🛠️ 9. Observability & Deployment Readiness

The system includes:

* **OpenTelemetry tracing**
* **Cloud Trace exporter** for distributed monitoring
* **Structured logging**
* **Spanner-backed persistent sessions** (via `DatabaseSessionService`)
* **Streamlit UI** for browsing reports

This allows:

* Pause/resume agents
* Debug pipeline runs
* Monitor performance and bottlenecks

This is a **production-grade** agent system.

---

# 📄 10. Final Outputs

### ✔️ **Recruiter Markdown Report**

Includes:

* Candidate-by-candidate assessment
* Skill evaluation
* Video analysis summary
* RAG-enhanced resume summaries
* Final ranking & recommendations
* Hiring decision notes

### ✔️ **JSON Shortlist**

Contains:

* Candidate IDs
* Fit scores
* Shortlisted candidates
* Screening reasons

### ✔️ **PDF Export**

Perfect for HR use and enterprise sharing.

### ✔️ **Streamlit Frontend**

Displays PDF and JSON in a clean dashboard.

---

# 🧪 11. Implementation Steps (What Was Learned)

During development, I learned how to:

* Build **Sequential**, **Parallel**, and **Loop Agents**
* Use **Gemini 2.5 Flash & Pro** models for different agent roles
* Write **custom tools** with strict I/O schemas
* Disable/enable **AFC (function calling)** where appropriate
* Integrate **OpenAPI specs** into toolsets
* Use **RemoteA2AAgent** for agent-to-agent skill evaluation
* Implement a custom **SQLite-based PersistentMemoryService** to maintain recruiter memory across sessions, improving reliability over default in-memory or pickle-based storage.
* Implement **robust retry logic**
* Export Markdown as **enterprise PDF** using wkhtmltopdf
* Build a scalable **multi-agent pipeline** with
  deterministic flow and parallelism

This project reflects a deep understanding of the ADK ecosystem.

---

# 🏆 12. Why This Project Is Valuable

### ✔️ Direct enterprise impact

Automates hiring, saves time, increases fairness.

### ✔️ Highly extensible

New tools, APIs, skill-testing agents, or evaluation logic can be plugged in instantly.

### ✔️ Demonstrates nearly every required ADK concept

* Multi-agent 
* Parallel agents 
* Loop agents 
* Tooling 
* OpenAPI 
* Google Search 
* Memory 
* A2A protocol 
* Observability 
* Deployment readiness 

### ✔️ Fully reproducible

The entire system works deterministically using real resume data and real tools.

---

# 🔮 13. Future Work

* Expand to ATS integrations (Greenhouse, Workday)
* Add coding evaluation agents with test cases
* Build recruiter analytics dashboards
* Add multilingual resume support
* Integrate with HR chatbots for onboarding

---

# 🎉 14. Conclusion

**AgentHireSense** is a fully independent, enterprise-ready multi-agent recruitment assistant that demonstrates the power of LLM agents when combined with real tool use, memory, A2A communication, and parallel orchestration.

It showcases how complex, high-value enterprise workflows can be automated with clarity, reliability, and explainability.