"""LLM interface — toggled by LLM_PROVIDER env var.
Supports: mock | openai | anthropic
"""
import json
from core.config import get_settings

settings = get_settings()


def get_llm_response(prompt: str, system: str = "") -> str:
    provider = settings.LLM_PROVIDER.lower()

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
        llm = ChatOpenAI(model="gpt-4o", api_key=settings.OPENAI_API_KEY)
        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        return llm.invoke(messages).content

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        from langchain_core.messages import HumanMessage, SystemMessage
        llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", api_key=settings.ANTHROPIC_API_KEY)
        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        return llm.invoke(messages).content

    else:
        return _mock_response(prompt)


def _mock_response(prompt: str) -> str:
    """Deterministic mock that returns plausible JSON for agent prompts."""
    if "extract" in prompt.lower() or "document" in prompt.lower():
        return json.dumps({
            "student_name": "Alice Johnson",
            "event_name": "Smart India Hackathon 2024",
            "event_type": "hackathon",
            "date_start": "2024-12-15",
            "date_end": "2024-12-16",
            "location": "IIT Madras, Chennai",
            "organizer": "Ministry of Education, Govt. of India",
            "confidence": 0.92,
            "flags": [],
            "verified": True,
        })
    if "policy" in prompt.lower() or "eligib" in prompt.lower():
        return json.dumps({
            "eligible": True,
            "attendance_ok": True,
            "od_count_ok": True,
            "duplicate": False,
            "route": ["class_advisor", "coordinator", "hod"],
            "notes": "Student meets all eligibility criteria.",
        })
    return json.dumps({"status": "ok", "message": "Mock LLM response"})
