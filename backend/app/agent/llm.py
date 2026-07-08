"""
LLM client setup using Groq.
Model docs: https://console.groq.com/docs/models
"""
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def get_llm(temperature: float = 0.2):
    """
    Returns a configured Groq LLM instance.
    llama-3.3-70b-versatile is fast and cheap — good for structured extraction tasks.
    Swap to llama-3.3-70b-versatile in .env if you need stronger reasoning.
    """
    return ChatGroq(
        model=GROQ_MODEL,
        temperature=temperature,
        api_key=os.getenv("GROQ_API_KEY"),
    )
