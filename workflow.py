import json
from typing import Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from config import OPENAI_API_KEY, OPENAI_MODEL, TEMPERATURE
from prompts import SYSTEM_PROMPT
from tools import extract_ip, extract_user, get_ip_reputation, get_user_activity, query_siem_logs


class SOCState(TypedDict, total=False):
    alert: str
    user: str
    ip: str
    ip_reputation: str
    user_activity: str
    siem_context: str
    severity: str
    verdict: str
    reason: str
    recommended_action: str
    route: str
    outcome: str
    final_response: str


def parse_alert(state: SOCState) -> SOCState:
    alert = state["alert"]
    return {
        "user": extract_user(alert) or "",
        "ip": extract_ip(alert) or "",
    }


def enrich_alert(state: SOCState) -> SOCState:
    return {
        "ip_reputation": get_ip_reputation(state.get("ip")),
        "user_activity": get_user_activity(state.get("user")),
        "siem_context": query_siem_logs(state["alert"]),
    }


def analyze_alert(state: SOCState) -> SOCState:
    model = ChatOpenAI(
        model=OPENAI_MODEL,
        temperature=TEMPERATURE,
        api_key=OPENAI_API_KEY,
    )

    evidence = f"""
Alert:
{state["alert"]}

Derived fields:
- User: {state.get("user", "unknown")}
- IP: {state.get("ip", "unknown")}

Collected evidence:
- IP reputation: {state.get("ip_reputation", "none")}
- User activity: {state.get("user_activity", "none")}
- SIEM context: {state.get("siem_context", "none")}
"""

    response = model.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=evidence),
        ]
    )
    payload = parse_llm_response(response.content)
    verdict = normalize_verdict(payload.get("verdict", "needs_review"))

    return {
        "severity": payload.get("severity", "medium"),
        "verdict": verdict,
        "reason": payload.get("reason", "The model did not provide a reason."),
        "recommended_action": payload.get(
            "recommended_action", "Escalate for analyst review."
        ),
        "route": route_verdict(verdict),
        "final_response": response.content,
    }


def parse_llm_response(content: str) -> dict[str, str]:
    try:
        data = json.loads(content)
        if isinstance(data, dict):
            return {str(key): str(value) for key, value in data.items()}
    except json.JSONDecodeError:
        pass

    return {
        "severity": "medium",
        "verdict": "needs_review",
        "reason": content.strip() or "The model response could not be parsed as JSON.",
        "recommended_action": "Escalate for analyst review.",
    }


def normalize_verdict(verdict: str) -> Literal["benign", "needs_review", "malicious"]:
    normalized = verdict.strip().lower()
    if normalized in {"benign", "needs_review", "malicious"}:
        return normalized  # type: ignore[return-value]
    return "needs_review"


def route_verdict(verdict: str) -> Literal["close", "escalate", "contain"]:
    if verdict == "benign":
        return "close"
    if verdict == "malicious":
        return "contain"
    return "escalate"


def route_after_analysis(state: SOCState) -> str:
    return state.get("route", "escalate")


def close_alert(state: SOCState) -> SOCState:
    outcome = (
        "Alert closed as benign. "
        f"Severity={state.get('severity', 'low')}. "
        f"Reason={state.get('reason', 'No reason provided.')}"
    )
    return {
        "outcome": outcome,
    }


def escalate_alert(state: SOCState) -> SOCState:
    outcome = (
        "Alert escalated to a human analyst for review. "
        f"Severity={state.get('severity', 'medium')}. "
        f"Recommended action={state.get('recommended_action', 'Review manually.')}"
    )
    return {
        "outcome": outcome,
    }


def contain_alert(state: SOCState) -> SOCState:
    outcome = (
        "Containment path selected. "
        f"Severity={state.get('severity', 'high')}. "
        f"Recommended action={state.get('recommended_action', 'Trigger containment playbook.')}"
    )
    return {
        "outcome": outcome,
    }


def build_workflow():
    graph = StateGraph(SOCState)
    graph.add_node("parse_alert", parse_alert)
    graph.add_node("enrich_alert", enrich_alert)
    graph.add_node("analyze_alert", analyze_alert)
    graph.add_node("close_alert", close_alert)
    graph.add_node("escalate_alert", escalate_alert)
    graph.add_node("contain_alert", contain_alert)

    graph.add_edge(START, "parse_alert")
    graph.add_edge("parse_alert", "enrich_alert")
    graph.add_edge("enrich_alert", "analyze_alert")
    graph.add_conditional_edges(
        "analyze_alert",
        route_after_analysis,
        {
            "close": "close_alert",
            "escalate": "escalate_alert",
            "contain": "contain_alert",
        },
    )
    graph.add_edge("close_alert", END)
    graph.add_edge("escalate_alert", END)
    graph.add_edge("contain_alert", END)

    return graph.compile()
