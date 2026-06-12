"""
Build a grounded prompt from retrieved chunks and call the LLM with strict
anti-hallucination rules. Reference implementation with placeholder values.
"""

import os
import anthropic

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

MODEL = "claude-haiku-4-5"

SYSTEM_RULES = """You are a knowledge assistant. Answer ONLY using the context provided below.

Rules:
1. If the context does not contain the answer, say: "I couldn't find that in the
   available documents." Do NOT guess or invent facts, sources, or numbers.
2. Never fabricate causes, policies, or technical explanations that are not in
   the context.
3. Quote figures and dates exactly as they appear in the context.
4. Keep answers concise and cite which document each fact comes from.
"""


def build_context(chunks: list[dict]) -> str:
    """Format retrieved chunks into a numbered context block."""
    blocks = []
    for i, c in enumerate(chunks, 1):
        source = c.get("metadata", {}).get("source", "unknown")
        blocks.append(f"[{i}] (source: {source})\n{c['content']}")
    return "\n\n".join(blocks)


def answer(question: str, chunks: list[dict]) -> str:
    context = build_context(chunks)
    msg = client.messages.create(
        model=MODEL,
        max_tokens=600,
        system=SYSTEM_RULES,
        messages=[{
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion: {question}",
        }],
    )
    return msg.content[0].text
