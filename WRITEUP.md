## **Writeup**

### **Introduction**

AgentHireSense is an AI-powered multi-agent recruitment platform built using **Google ADK**, **Gemini 2.5**, and **tool-based reasoning**. The system automates the entire hiring pipeline—parsing job descriptions, reading resumes, analyzing interview videos, evaluating skills, generating structured reports, and supporting interactive Q&A.

The solution is built around the idea that recruitment is not a single task but a multi-step workflow that maps perfectly to a **multi-agent architecture**.

---

## **Architecture & Design**

### **1. Sequential Pipeline for Deterministic Flow**

The `root_agent` orchestrates all agents in sequence:
(Defined in: `src/agents/pipeline.py` )

1. InputParserAgent
2. JDParserAgent
3. PreferenceAgent
4. ResumeIngestionAgent
5. **ParallelEvaluationStage**
6. SummaryAgent

This ensures clarity, modularity, and testability.

---

### **2. Parallel Evaluation Stage for Speed**

Five agents run **simultaneously**:

* Resume Screening
* Skill Evaluation
* Interview Video Analysis
* A2A Skill Testing
* Relocation & Holiday Insights
* Resume RAG Summary

This reduces execution time dramatically and demonstrates real parallelism in ADK.

---

### **3. Tool-Driven LLM Reasoning**

One of the strongest learnings was designing *LLMs that don't hallucinate*.
To ensure accuracy:

* Resume parsing uses `pdf_to_text()` instead of model hallucination.
* Video analysis uses FFmpeg + Whisper via tool calls.
* Skill evaluation uses Google Search tool.
* Holiday insights use OpenAPI specifications.

I learned how to:

* Write tool schemas
* Return structured JSON from tools
* Integrate remote APIs
* Disable automatic function calling (`no_afc`) when needed
  (See: models_config.py for AFC disabled models )

This taught me how **LLM tool routing** works at scale.

---

### **4. A2A Protocol (Agent-to-Agent Communication)**

Through `RemoteA2aAgent`, the system dynamically checks if an external expert agent exists and routes queries to it.
(Implementation: a2a_skill_client.py )

I learned how ADK enables:

* Inter-agent interoperability
* Remote agent invocation
* Modular skill testing

---

### **5. Loop Agent for Interactive Follow-Up**

Your interactive follow-up agent uses:

* A controller that checks stop commands
* A worker that answers recruiter questions
* Max 5 loops

(Defined in: follow_up.py )

I learned:

* How loop control JSON must be strictly formatted
* How to maintain state across follow-up calls

---

### **6. Deployment & Observability**

Using:

* **Streamlit UI**
* **Spanner-backed sessions** (persistent)
* **OpenTelemetry tracing**
* **PDF and JSON export tools**

I learned:

* How to initialize Vertex AI correctly
* How to attach Cloud Trace exporters
* How session persistence enables pause/resume agents

---

### **7. Long-Term Memory**

Recruiter preferences stored using `InMemoryMemoryService`.
(Reference: memory_tools.py )

I learned how to:

* Store recruiter preferences
* Query memory inside an agent
* Merge preferences with job descriptions

---

### **8. Final Report Generation**

The SummaryAgent uses:

* A tool call to `save_shortlist()`
* Strict JSON output
* Markdown generation
* PDF export

This taught me:

* How to produce deterministic outputs
* How to integrate custom tool-based ATS workflows

---
