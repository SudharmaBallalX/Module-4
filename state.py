from typing import TypedDict


class AgentState(TypedDict):
    user_input: str
    ai_response: str
    approved: bool
    status: str
    order_id: str
    order_status: str
    history: list[dict]
    trace: list[str]