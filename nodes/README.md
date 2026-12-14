# ✨ Sudharma's Agent — Stateful Multi-Turn AI & Order Workflow

A persistent, multi-turn AI chat application built with **LangGraph**, **SQLite (`SqliteSaver`)**, **Google Gemini API**, and **Streamlit**. 

The application combines a Gemini-inspired dark-mode UI with real-time **LangGraph execution trace visualization**, dynamic conditional routing, and SQLite-backed conversation memory across browser reloads.

---

## 🚀 Key Features

* **Stateful Multi-Turn Memory:** Persists full conversation histories per `thread_id` in SQLite (`checkpoints.db`) using LangGraph's `SqliteSaver`.
* **Dynamic Conditional Routing:** Automatically routes user queries between general AI conversation (`chatbot`) and order-tracking/cancellation workflows (`order_check` $\rightarrow$ `refund` or `dispatch`).
* **Live Workflow Trace Bar:** Displays the exact graph traversal path (`START` $\rightarrow$ `...` $\rightarrow$ `END`) and final workflow state under every assistant response.
* **Session Management Sidebar:** Create new chat threads, switch between saved sessions, delete individual conversations, or wipe all chat history from SQLite.
* **Dual Interfaces:** Includes both a full Streamlit web app (`app.py`) and a terminal CLI runner (`main.py`).

---

## 🧠 LangGraph Architecture

The workflow is defined as a `StateGraph` operating on a shared `AgentState` (`TypedDict`):

```text
                       ┌──► [chatbot] ───────────────────────┐
                       │                                     ▼
[START] ──(router)─────┼──► [order_check] ──┬─(cancelled)──► [refund] ───► [response] ──► [END]
                                            │                                  ▲
                                            └─(active)─────► [dispatch] ───────┘



#"123": "cancelled",
    "456": "confirmed",
    "789": "packed",

 to run this 
 pip install streamlit langgraph langgraph-checkpoint-sqlite google-genai python-dotenv
    streamlit run app.py