"""
Shared NVIDIA LLM client for all agents.
Uses OpenAI-compatible SDK pointing at NVIDIA's integration endpoint.
"""
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

_client = None

def get_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("NVIDIA_API_KEY", "")
        if not api_key:
            raise ValueError("NVIDIA_API_KEY is not set in .env")
        _client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key,
        )
    return _client

MODEL = "openai/gpt-oss-120b"

def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.7, max_tokens: int = 1024) -> str:
    """
    Synchronous helper that calls NVIDIA's LLM and returns the full text.
    Handles streaming internally and concatenates into a single response string.
    """
    client = get_client()
    completion = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        top_p=1,
        max_tokens=max_tokens,
        stream=True,
    )

    result_parts = []
    for chunk in completion:
        if not getattr(chunk, "choices", None):
            continue
        # Capture reasoning content if present
        reasoning = getattr(chunk.choices[0].delta, "reasoning_content", None)
        if reasoning:
            result_parts.append(reasoning)
        if chunk.choices[0].delta.content is not None:
            result_parts.append(chunk.choices[0].delta.content)

    return "".join(result_parts)
