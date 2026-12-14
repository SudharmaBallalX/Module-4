import uuid
import streamlit as st
from graph import (
    create_graph,
    delete_all_chat_threads,
    delete_chat_thread,
    list_chat_sessions,
    load_thread_history,
)

st.set_page_config(
    page_title="Sudharma's Agent",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- High-Contrast Theme CSS ---
st.markdown(
    """
    <style>
    /* Main canvas: soft dark slate, never harsh pure black */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background-color: #0E1117 !important;
        color: #F8FAFC !important;
        font-family: 'Segoe UI', system-ui, sans-serif;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #131822 !important;
        border-right: 1px solid #2D3546 !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stCaption {
        color: #F1F5F9 !important;
        opacity: 1 !important;
    }

    /* Gradient Greeting */
    .agent-greeting {
        font-size: 3rem;
        font-weight: 600;
        background: linear-gradient(90deg, #60A5FA, #A78BFA, #F472B6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-top: 5rem;
        margin-bottom: 0.3rem;
    }
    .agent-sub {
        font-size: 1.45rem;
        color: #E2E8F0;
        font-weight: 400;
        margin-bottom: 2rem;
    }

    /* Chat message containers */
    [data-testid="stChatMessage"] {
        background-color: #1E2533 !important;
        border: 1px solid #334155 !important;
        border-radius: 16px !important;
        padding: 1rem 1.25rem !important;
        margin: 0.75rem auto !important;
        max-width: 820px !important;
    }

    /* Ensure ALL text elements inside chat bubbles and markdown have high contrast */
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] div,
    [data-testid="stChatMessage"] h1,
    [data-testid="stChatMessage"] h2,
    [data-testid="stChatMessage"] h3,
    [data-testid="stChatMessage"] h4,
    [data-testid="stChatMessage"] h5,
    [data-testid="stChatMessage"] h6,
    [data-testid="stChatMessage"] strong,
    [data-testid="stChatMessage"] em,
    [data-testid="stChatMessage"] td,
    [data-testid="stChatMessage"] th,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4,
    [data-testid="stMarkdownContainer"] td,
    [data-testid="stMarkdownContainer"] th {
        color: #F8FAFC !important;
        opacity: 1 !important;
    }

    /* LangGraph execution flow pill bar */
    .graph-trace-box {
        margin-top: 0.85rem;
        padding: 0.55rem 0.85rem;
        background-color: #111827;
        border: 1px solid #334155;
        border-radius: 10px;
        font-size: 0.85rem;
        color: #E2E8F0 !important;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.4rem;
    }
    .graph-node-pill {
        background-color: #1D4ED8;
        color: #FFFFFF !important;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .graph-node-edge {
        background-color: #334155;
        color: #93C5FD !important;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .graph-arrow {
        color: #94A3B8 !important;
        font-weight: 700;
    }
    .graph-status-tag {
        margin-left: auto;
        color: #6EE7B7 !important;
        font-weight: 600;
        font-size: 0.8rem;
    }

    /* Links inside responses */
    [data-testid="stChatMessage"] a,
    [data-testid="stMarkdownContainer"] a {
        color: #7DD3FC !important;
        text-decoration: underline !important;
    }

    /* Blockquotes inside responses */
    [data-testid="stChatMessage"] blockquote,
    [data-testid="stMarkdownContainer"] blockquote {
        border-left: 4px solid #60A5FA !important;
        background-color: #141923 !important;
        padding: 0.5rem 0.9rem !important;
        border-radius: 0 8px 8px 0 !important;
        color: #E2E8F0 !important;
    }

    /* Inline code and fenced code blocks */
    [data-testid="stChatMessage"] code,
    [data-testid="stMarkdownContainer"] code {
        background-color: #0B0F17 !important;
        color: #93C5FD !important;
        padding: 0.15rem 0.4rem !important;
        border-radius: 6px !important;
    }
    [data-testid="stChatMessage"] pre,
    [data-testid="stMarkdownContainer"] pre {
        background-color: #0B0F17 !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        padding: 0.85rem !important;
    }
    [data-testid="stChatMessage"] pre code,
    [data-testid="stMarkdownContainer"] pre code {
        background-color: transparent !important;
        color: #E2E8F0 !important;
        padding: 0 !important;
    }

    /* Bottom chat input bar */
    [data-testid="stChatInput"] {
        max-width: 820px !important;
        margin: 0 auto !important;
        background-color: transparent !important;
    }
    [data-testid="stChatInput"] > div {
        background-color: #1E2533 !important;
        border: 1px solid #475569 !important;
        border-radius: 28px !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: transparent !important;
        color: #FFFFFF !important;
        caret-color: #60A5FA !important;
        padding: 12px 18px !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #CBD5E1 !important;
    }

    /* Buttons (New chat, sidebar chat sessions, delete) */
    div.stButton > button {
        background-color: #1E2533 !important;
        color: #F8FAFC !important;
        border: 1px solid #3B475E !important;
        border-radius: 14px !important;
        padding: 0.45rem 0.9rem !important;
        font-weight: 500 !important;
        text-align: left !important;
    }
    div.stButton > button * {
        color: #F8FAFC !important;
    }
    div.stButton > button:hover {
        background-color: #2563EB !important;
        border-color: #60A5FA !important;
        color: #FFFFFF !important;
    }
    div.stButton > button:hover * {
        color: #FFFFFF !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_graph():
    graph, connection = create_graph()
    return graph, connection


graph, conn = load_graph()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []


def start_new_chat():
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.messages = []


def switch_thread_callback(tid: str):
    st.session_state.thread_id = tid
    st.session_state.messages = load_thread_history(graph, tid)


def remove_thread_callback(tid: str):
    delete_chat_thread(conn, tid)
    if tid == st.session_state.thread_id:
        start_new_chat()


def clear_all_chats_callback():
    delete_all_chat_threads(conn, graph)
    start_new_chat()


def render_graph_trace(trace: list[str], status: str = "completed"):
    steps = trace or ["START", "chatbot", "response", "END"]
    parts = []
    for idx, step in enumerate(steps):
        css_cls = "graph-node-edge" if step in ("START", "END") else "graph-node-pill"
        parts.append(f'<span class="{css_cls}">{step}</span>')
        if idx < len(steps) - 1:
            parts.append('<span class="graph-arrow">→</span>')

    flow_html = "".join(parts)
    st.markdown(
        f"""
        <div class="graph-trace-box">
            <span><strong>Flow:</strong></span>
            {flow_html}
            <span class="graph-status-tag">State: {status}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


with st.sidebar:
    st.markdown("### ✨ Previous Chats")
    st.button(
        "＋ New chat",
        use_container_width=True,
        key="sidebar_new_chat",
        on_click=start_new_chat,
    )

    st.divider()

    sessions = list_chat_sessions(conn, graph)
    if not sessions:
        st.caption("No saved chats yet.")
    else:
        for idx, sess in enumerate(sessions, start=1):
            tid = sess["thread_id"]
            chat_name = f"Chat {idx}"
            is_active = tid == st.session_state.thread_id
            label = f"▸ {chat_name}" if is_active else chat_name

            col_chat, col_del = st.columns([5, 1])
            with col_chat:
                st.button(
                    label,
                    key=f"session_{tid}",
                    use_container_width=True,
                    on_click=switch_thread_callback,
                    args=(tid,),
                )
            with col_del:
                st.button(
                    "🗑️",
                    key=f"delete_{tid}",
                    help="Delete chat",
                    use_container_width=True,
                    on_click=remove_thread_callback,
                    args=(tid,),
                )

        st.divider()
        st.button(
            "Clear all chats",
            use_container_width=True,
            key="clear_all_chats_btn",
            on_click=clear_all_chats_callback,
        )


def handle_prompt(prompt_text: str):
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    current_state = graph.get_state(config)
    existing_history = []
    if current_state and current_state.values:
        existing_history = current_state.values.get("history") or []

    initial_state = {
        "user_input": prompt_text,
        "ai_response": "",
        "approved": False,
        "status": "started",
        "order_id": "",
        "order_status": "",
        "history": existing_history,
        "trace": ["START"],
    }

    result = graph.invoke(initial_state, config=config)
    default_trace = result.get("trace") or ["START", "chatbot", "response", "END"]
    default_status = result.get("status") or "completed"

    updated_history = result.get("history")
    if isinstance(updated_history, list) and updated_history:
        enriched = []
        for m in updated_history:
            if isinstance(m, dict) and m.get("role") in ("user", "assistant"):
                item = {"role": m["role"], "content": m.get("content", "")}
                if m["role"] == "assistant":
                    item["trace"] = m.get("trace") or default_trace
                    item["status"] = m.get("status") or default_status
                enriched.append(item)
        st.session_state.messages = enriched
    else:
        reply = result.get("ai_response", "")
        st.session_state.messages.append({"role": "user", "content": prompt_text})
        st.session_state.messages.append({
            "role": "assistant",
            "content": reply,
            "trace": default_trace,
            "status": default_status,
        })


if not st.session_state.messages:
    _, center_col, _ = st.columns([1, 4, 1])
    with center_col:
        st.markdown('<div class="agent-greeting">Sudharma\'s Agent</div>', unsafe_allow_html=True)
        st.markdown('<div class="agent-sub">How can I help you today?</div>', unsafe_allow_html=True)
else:
    for msg in st.session_state.messages:
        avatar = "👤" if msg["role"] == "user" else "✨"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                render_graph_trace(
                    msg.get("trace", ["START", "chatbot", "response", "END"]),
                    msg.get("status", "completed"),
                )

if user_prompt := st.chat_input("Ask Sudharma's Agent..."):
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_prompt)

    with st.chat_message("assistant", avatar="✨"):
        with st.spinner("Thinking..."):
            handle_prompt(user_prompt)
            latest_msg = st.session_state.messages[-1]
            st.markdown(latest_msg["content"])
            render_graph_trace(
                latest_msg.get("trace", ["START", "chatbot", "response", "END"]),
                latest_msg.get("status", "completed"),
            )
    st.rerun()