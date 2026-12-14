import os
import re

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)

# Sample orders for testing order tracking / cancellation / refund / dispatch flow
SAMPLE_ORDERS = {
    "123": "cancelled",
    "456": "confirmed",
    "789": "packed",
}


def _append_trace(state: dict, node_name: str) -> list[str]:
    trace = list(state.get("trace") or ["START"])
    if not trace or trace[-1] != node_name:
        trace.append(node_name)
    return trace


def _finalize_history(state: dict, reply_text: str, trace_so_far: list[str], status: str) -> list[dict]:
    history = list(state.get("history") or [])
    prompt_text = state["user_input"]
    full_trace = list(trace_so_far) + ["response", "END"]
    return history + [
        {"role": "user", "content": prompt_text},
        {
            "role": "assistant",
            "content": reply_text,
            "trace": full_trace,
            "status": status,
        },
    ]


def order_check_node(state):
    """Check order status from user input (e.g., 'track order 123' or 'cancel order 123')."""
    prompt_text = state["user_input"]
    lower_text = prompt_text.lower()
    trace = _append_trace(state, "order_check")

    match = re.search(r"\b(\d+)\b", prompt_text)
    order_id = match.group(1) if match else "123"

    # If user explicitly says cancel, treat order as cancelled; otherwise look up sample order
    if "cancel" in lower_text:
        order_status = "cancelled"
    else:
        order_status = SAMPLE_ORDERS.get(order_id, "confirmed")

    return {
        "order_id": order_id,
        "order_status": order_status,
        "status": f"checked_order_{order_status}",
        "trace": trace,
    }


def refund_node(state):
    """Initiate refund when order is cancelled."""
    order_id = state.get("order_id", "123")
    trace = _append_trace(state, "refund")
    reply = (
        f"**Order #{order_id} is cancelled.**\n\n"
        f"Refund has been **initiated** back to your original payment method. "
        f"You will receive the confirmation shortly."
    )
    status = "refund_initiated"
    history = _finalize_history(state, reply, trace, status)

    return {
        "ai_response": reply,
        "status": status,
        "trace": trace,
        "history": history,
    }


def dispatch_node(state):
    """Proceed to dispatch when order is active/not cancelled."""
    order_id = state.get("order_id", "123")
    order_status = state.get("order_status", "confirmed")
    trace = _append_trace(state, "dispatch")
    reply = (
        f"**Order #{order_id} is {order_status} (not cancelled).**\n\n"
        f"Proceeding to **dispatch** for delivery."
    )
    status = "proceeding_to_dispatch"
    history = _finalize_history(state, reply, trace, status)

    return {
        "ai_response": reply,
        "status": status,
        "trace": trace,
        "history": history,
    }


def chatbot_node(state):
    """General multi-turn Gemini response node."""
    history = state.get("history") or []
    prompt_text = state["user_input"]
    trace = _append_trace(state, "chatbot")

    contents = []
    for item in history:
        role = item.get("role")
        text = item.get("content", "")
        if role in ("user", "assistant") and text:
            contents.append(f"{role.capitalize()}: {text}")
    contents.append(f"User: {prompt_text}")

    response = client.models.generate_content(
        model=MODEL,
        contents="\n".join(contents)
    )

    reply_text = response.text or "No response generated."
    status = "completed"
    history = _finalize_history(state, reply_text, trace, status)

    return {
        "ai_response": reply_text,
        "history": history,
        "status": status,
        "trace": trace,
    }