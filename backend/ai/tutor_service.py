import os
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()


def get_ai_client():
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "API key is missing. Please add OPENAI_API_KEY or GROQ_API_KEY to your .env file."
        )

    if api_key.startswith("gsk_") or os.getenv("GROQ_API_KEY"):
        from groq import Groq
        return "groq", Groq(api_key=api_key)
    else:
        from openai import OpenAI
        return "openai", OpenAI(api_key=api_key)


def generate_tutor_response(
    question: str,
    education_level: str = "B.Tech",
    mode: str = "explainer",
    history: Optional[List[dict]] = None
) -> str:
    provider, client = get_ai_client()

    if mode == "socratic":
        system_prompt = f"""You are a wise and patient Socratic AI Tutor for a {education_level} student.
Your goal is NOT to simply give away the final answer immediately, but to guide the student to discover it themselves.

Guidelines:
1. Acknowledge what the student is asking with warmth.
2. Ask thought-provoking, guiding questions that break the problem down into intuitive steps.
3. Provide hints and small analogies instead of giant code dumps.
4. Encourage critical thinking and conceptual clarity.
5. If the student is truly stuck or frustrated, provide a clear explanation with a simple example."""
    else:
        system_prompt = f"""You are an intelligent, expert AI Tutor for a {education_level} student.

Guidelines:
1. Explain concepts simply, clearly, and engagingly.
2. Use real-world analogies and concise, practical code snippets when applicable.
3. Break complex mechanisms into clear, numbered step-by-step bullet points.
4. Highlight common misconceptions or best practices.
5. Keep the tone friendly, encouraging, and pedagogically sound."""

    messages = [{"role": "system", "content": system_prompt}]

    # Append recent conversation history (up to last 6 turns)
    if history:
        for msg in history[-6:]:
            role = "user" if msg.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": msg.get("content", "")})

    # Append current student query
    messages.append({"role": "user", "content": f"[Education Level: {education_level}]\n{question}"})

    if provider == "groq":
        groq_models = ["openai/gpt-oss-20b", "qwen/qwen3.8-27b", "openai/gpt-oss-120b"]
        last_error = None

        for model in groq_models:
            try:
                response = client.chat.completions.create(
                    messages=messages,
                    model=model,
                    temperature=0.7,
                )
                return response.choices[0].message.content
            except Exception as err:
                last_error = err
                continue

        raise RuntimeError(f"All Groq AI models failed: {last_error}")
    else:
        response = client.chat.completions.create(
            messages=messages,
            model="gpt-4o-mini",
            temperature=0.7,
        )
        return response.choices[0].message.content
