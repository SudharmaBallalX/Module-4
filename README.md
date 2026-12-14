# Sudharma's Agent

A multi-turn AI chat application built with LangGraph, Google Gemini, and Streamlit. The app maintains persistent conversations in SQLite and can route requests through an order tracking workflow.

## Features

- General chat powered by Google Gemini
- Persistent, multi-turn conversation history
- Multiple named chat sessions backed by SQLite
- Order lookup, cancellation, refund, and dispatch routing
- LangGraph execution trace displayed beneath each assistant response
- Streamlit web interface and terminal CLI

## Project Structure

```text
app.py          Streamlit web interface
main.py         Terminal chat interface
graph.py        LangGraph workflow and SQLite session helpers
state.py        Shared agent state definition
nodes/
  chatbot.py    Gemini chat and order workflow nodes
  response.py   Final response node
  approval.py   Optional human approval helper
checkpoints.db  Persistent LangGraph conversation data
```

## Workflow

```text
START
  |-- order action --> order_check --> cancelled --> refund --> response --> END
  |                                  `-> active ----> dispatch -> response -> END
  `-- general query ------------------------------> chatbot -> response -> END
```

The app recognizes phrases such as `track order`, `check order`, `cancel order`, and `refund order`. If no number is included, order `123` is used.

Sample orders:

| Order ID | Status |
| --- | --- |
| `123` | cancelled |
| `456` | confirmed |
| `789` | packed |

Cancelling any order explicitly marks it as cancelled.

## Requirements

- Python 3.10 or newer
- A Google Gemini API key

## Installation

From the project directory in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Do not commit `.env` or expose your API key in source code or screenshots.

## Run the Streamlit App

```powershell
streamlit run app.py
```

Then open the local URL printed by Streamlit.

The sidebar allows you to:

- Start a new chat
- Switch between saved conversations
- Delete a conversation
- Clear all conversations

## Run the Terminal Interface

```powershell
python main.py
```

Enter `exit` to stop the CLI.

## Generated Data

Conversation checkpoints are stored in `checkpoints.db` along with SQLite sidecar files. These files are created automatically and allow sessions to survive application restarts.
