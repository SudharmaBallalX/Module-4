import sqlite3
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from state import AgentState

from nodes.chatbot import (
    chatbot_node,
    dispatch_node,
    order_check_node,
    refund_node,
)
from nodes.response import response_node


def _route_from_start(state: AgentState) -> str:
    text = (state.get("user_input") or "").lower().strip()

    # Only route to order_check for explicit order-action commands
    action_phrases = (
        "track order",
        "track my order",
        "check order",
        "order status",
        "cancel order",
        "cancel my order",
        "refund order",
        "dispatch order",
    )
    if any(phrase in text for phrase in action_phrases):
        return "order_check"

    return "chatbot"


def _route_after_order_check(state: AgentState) -> str:
    if (state.get("order_status") or "").lower() == "cancelled":
        return "refund"
    return "dispatch"


def _response_with_trace(state: AgentState):
    trace = list(state.get("trace") or ["START", "chatbot"])
    if not trace or trace[-1] != "response":
        trace.append("response")
    if trace[-1] != "END":
        trace.append("END")

    history = list(state.get("history") or [])
    status = state.get("status") or "completed"
    if history and history[-1].get("role") == "assistant":
        history[-1] = {
            **history[-1],
            "trace": trace,
            "status": status,
        }

    node_out = response_node(state)
    if not isinstance(node_out, dict):
        node_out = {}

    return {
        **node_out,
        "approved": True,
        "status": status,
        "trace": trace,
        "history": history,
    }


def create_graph():
    builder = StateGraph(AgentState)

    builder.add_node("order_check", order_check_node)
    builder.add_node("refund", refund_node)
    builder.add_node("dispatch", dispatch_node)
    builder.add_node("chatbot", chatbot_node)
    builder.add_node("response", _response_with_trace)

    # Conditional entry: explicit order actions -> order_check, everything else -> chatbot
    builder.add_conditional_edges(
        START,
        _route_from_start,
        {
            "order_check": "order_check",
            "chatbot": "chatbot",
        },
    )

    # Conditional branch after order_check: cancelled -> refund, else -> dispatch
    builder.add_conditional_edges(
        "order_check",
        _route_after_order_check,
        {
            "refund": "refund",
            "dispatch": "dispatch",
        },
    )

    builder.add_edge("refund", "response")
    builder.add_edge("dispatch", "response")
    builder.add_edge("chatbot", "response")
    builder.add_edge("response", END)

    conn = sqlite3.connect("checkpoints.db", check_same_thread=False)
    checkpointer = SqliteSaver(conn)

    graph = builder.compile(
        checkpointer=checkpointer
    )

    return graph, conn


def _extract_messages_from_values(values: dict) -> list[dict]:
    if not isinstance(values, dict):
        return []

    default_trace = values.get("trace") or ["START", "chatbot", "response", "END"]
    default_status = values.get("status") or "completed"

    history = values.get("history")
    if isinstance(history, list) and history:
        cleaned = []
        for m in history:
            if isinstance(m, dict) and m.get("role") in ("user", "assistant"):
                text = m.get("content")
                if text is not None and str(text).strip() != "":
                    entry = {"role": m["role"], "content": str(text)}
                    if m["role"] == "assistant":
                        entry["trace"] = m.get("trace") or default_trace
                        entry["status"] = m.get("status") or default_status
                    cleaned.append(entry)
        if cleaned:
            return cleaned

    restored = []
    if values.get("user_input"):
        restored.append({"role": "user", "content": str(values["user_input"])})
    if values.get("ai_response"):
        restored.append({
            "role": "assistant",
            "content": str(values["ai_response"]),
            "trace": default_trace,
            "status": default_status,
        })
    return restored


def load_thread_history(graph, thread_id: str) -> list[dict]:
    """Restore full conversation history from LangGraph state for a given thread_id."""
    config = {"configurable": {"thread_id": thread_id}}

    state_snapshot = graph.get_state(config)
    if state_snapshot and state_snapshot.values:
        msgs = _extract_messages_from_values(state_snapshot.values)
        if msgs:
            return msgs

    for snap in graph.get_state_history(config):
        if snap and snap.values:
            msgs = _extract_messages_from_values(snap.values)
            if msgs:
                return msgs

    return []


def list_chat_sessions(conn, graph) -> list[dict]:
    """Return one entry per unique thread_id that has at least one saved message."""
    checkpointer = SqliteSaver(conn)
    seen_threads: dict[str, str] = {}

    for item in checkpointer.list(None):
        config = item.config or {}
        tid = config.get("configurable", {}).get("thread_id")
        if not tid:
            continue

        ts = ""
        if isinstance(item.checkpoint, dict):
            ts = str(item.checkpoint.get("ts", ""))

        if tid not in seen_threads or ts > seen_threads[tid]:
            seen_threads[tid] = ts

    sessions = []
    for tid, ts in seen_threads.items():
        msgs = load_thread_history(graph, tid)
        if not msgs:
            continue
        sessions.append({
            "thread_id": tid,
            "ts": ts,
        })

    sessions.sort(key=lambda s: s["ts"], reverse=True)
    return sessions


def delete_chat_thread(conn, thread_id: str) -> None:
    """Delete all checkpoints and writes for a thread_id from SQLite checkpointer."""
    checkpointer = SqliteSaver(conn)
    checkpointer.delete_thread(thread_id)


def delete_all_chat_threads(conn, graph) -> None:
    """Delete every saved thread from LangGraph's SQLite checkpointer."""
    checkpointer = SqliteSaver(conn)
    thread_ids = set()
    for item in checkpointer.list(None):
        config = item.config or {}
        tid = config.get("configurable", {}).get("thread_id")
        if tid:
            thread_ids.add(tid)
    for tid in thread_ids:
        checkpointer.delete_thread(tid)