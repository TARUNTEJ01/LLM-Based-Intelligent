import os
from dotenv import load_dotenv

load_dotenv()


def get_ai_client():
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "API key is missing. Please add OPENAI_API_KEY or GROQ_API_KEY to your .env file."
        )

    # Detect if Groq key
    if api_key.startswith("gsk_") or os.getenv("GROQ_API_KEY"):
        from groq import Groq
        return "groq", Groq(api_key=api_key)
    else:
        from openai import OpenAI
        return "openai", OpenAI(api_key=api_key)


def ask_tutor(question, education_level="B.Tech"):
    provider, client = get_ai_client()

    prompt = f"""You are an intelligent AI tutor.

Student education level: {education_level}

Student question:
{question}

Instructions:
1. Explain the answer in simple language.
2. Give a clear example when useful.
3. Break difficult concepts into small steps.
4. Do not assume advanced knowledge.
5. Encourage the student to understand rather than just memorize."""

    if provider == "groq":
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful and knowledgeable AI Tutor."},
                {"role": "user", "content": prompt}
            ],
            model="openai/gpt-oss-20b"
        )
        return response.choices[0].message.content
    else:
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful and knowledgeable AI Tutor."},
                {"role": "user", "content": prompt}
            ],
            model="gpt-4o-mini"
        )
        return response.choices[0].message.content