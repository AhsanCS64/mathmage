"""The notebook's LangChain agent workflow with a free-tier hosted chat model."""

import os
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from tools import MATH_TOOLS


SYSTEM_PROMPT = """You are Math Mage, a clear and careful mathematical assistant.
For arithmetic, powers, and square roots, call the appropriate available tool for
each calculation. For multi-step problems, call tools in sequence. Give the final
answer concisely, using the returned tool values. Never claim you used a tool if
you did not. If a tool returns an error, explain it; do not invent a numeric result.
Pass clean, ordered numeric inputs to tools, without thousands separators:
addition/subtraction/multiplication/division accept numbers separated by spaces
or commas; power_tool accepts two numbers such as '5 3'; square_root accepts one.
For subtraction or division, preserve operand order. Convert number words to
digits before calling tools. If the request is ambiguous, ask for clarification.
Do not claim to support operations for which no tool is available."""


class ConfigurationError(ValueError):
    """A required credential or project setting is missing."""


@dataclass
class Turn:
    answer: str
    calls: list[dict]
    messages: list


def build_agent(settings: dict | None = None):
    """Keep create_agent and its math tools; use a hosted tool-calling model."""
    settings = settings or {}
    api_key = settings.get("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ConfigurationError("Set GOOGLE_API_KEY to connect the assistant.")
    model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", api_key=api_key, vertexai=False)
    return create_agent(model=model, tools=MATH_TOOLS, system_prompt=SYSTEM_PROMPT)


def run_turn(agent, question: str, history: list | None = None) -> Turn:
    """Run one real agent invocation and extract its actual tool messages."""
    question = question.strip()
    if not question:
        raise ValueError("Type a math question to get started.")
    if len(question) > 2000:
        raise ValueError("Please keep your question under 2,000 characters.")

    previous = list(history or [])
    response = agent.invoke(
        {"messages": previous + [HumanMessage(content=question)]},
        config={"recursion_limit": 16},
    )
    messages = response["messages"]
    new_messages = messages[len(previous):]
    if not messages or not isinstance(messages[-1], AIMessage):
        raise RuntimeError("The agent did not return a final response. Please try again.")

    pending = {}
    calls = []
    for message in new_messages:
        if isinstance(message, AIMessage):
            for call in message.tool_calls:
                pending[call["id"]] = call
        elif isinstance(message, ToolMessage):
            call = pending.get(message.tool_call_id)
            calls.append({
                "name": message.name or (call or {}).get("name", "tool"),
                "args": (call or {}).get("args", {}),
                "result": str(message.content),
                "status": message.status,
            })
    # Newer chat models may return a list of text/thought blocks instead of
    # a plain string; LangChain's text property collects the visible text.
    answer = messages[-1].text
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("The agent returned an empty answer. Please try again.")
    return Turn(answer=answer, calls=calls, messages=messages)
