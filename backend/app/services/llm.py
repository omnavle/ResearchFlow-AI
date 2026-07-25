"""
services/llm.py
-----------------
Single place to construct the LangChain chat model used by every agent.
Using Groq gives us very fast inference, which matters for a multi-agent
pipeline that calls the LLM several times per research run.
"""

from langchain_groq import ChatGroq

from app.config import settings


def get_llm(temperature: float = 0.3) -> ChatGroq:
    """Return a configured Groq chat model.

    temperature is exposed per-call because different agents want
    different behaviour: the Planner/Critic want low temperature
    (consistent, structured output) while the Writer can use a touch
    more creativity.
    """
    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=temperature,
    )
