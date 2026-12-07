import json
import re
from typing import List, Dict, Any
from .tutor_service import get_ai_client


def generate_ai_quiz(
    topic: str = "Python",
    difficulty: str = "Intermediate",
    education_level: str = "B.Tech",
    num_questions: int = 5
) -> Dict[str, Any]:
    provider, client = get_ai_client()

    system_prompt = """You are an expert educational assessment creator.
Generate a structured multiple-choice quiz based on the user's requested topic, difficulty level, and education level.

CRITICAL REQUIREMENT:
You MUST return ONLY a valid raw JSON object without any markdown code blocks, backticks, or extra text.

The JSON structure must exactly match:
{
  "topic": "string",
  "difficulty": "string",
  "questions": [
    {
      "question_id": 1,
      "question": "Clear, specific question text here?",
      "options": [
        {"id": "A", "text": "Option A text"},
        {"id": "B", "text": "Option B text"},
        {"id": "C", "text": "Option C text"},
        {"id": "D", "text": "Option D text"}
      ],
      "correct_answer": "A",
      "explanation": "Detailed explanation why A is correct."
    }
  ]
}"""

    user_prompt = f"Topic: {topic}\nDifficulty: {difficulty}\nEducation Level: {education_level}\nNumber of Questions: {num_questions}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    raw_response = ""
    if provider == "groq":
        for model in ["openai/gpt-oss-20b", "qwen/qwen3.8-27b", "openai/gpt-oss-120b"]:
            try:
                chat = client.chat.completions.create(
                    messages=messages,
                    model=model,
                    temperature=0.4,
                    response_format={"type": "json_object"}
                )
                raw_response = chat.choices[0].message.content
                break
            except Exception:
                continue
    else:
        chat = client.chat.completions.create(
            messages=messages,
            model="gpt-4o-mini",
            temperature=0.4,
            response_format={"type": "json_object"}
        )
        raw_response = chat.choices[0].message.content

    # Clean response if markdown fences are present
    cleaned = re.sub(r"^```json\s*", "", raw_response.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"^```\s*", "", cleaned.strip(), flags=re.MULTILINE)
    cleaned = cleaned.strip("` \n")

    try:
        data = json.loads(cleaned)
        return data
    except Exception as e:
        # Fallback reliable template if JSON parsing failed
        return {
            "topic": topic,
            "difficulty": difficulty,
            "questions": [
                {
                    "question_id": 1,
                    "question": f"Which of the following is a key fundamental concept in {topic}?",
                    "options": [
                        {"id": "A", "text": "Modularity and reusability"},
                        {"id": "B", "text": "Unstructured infinite loops"},
                        {"id": "C", "text": "Manual memory corruption"},
                        {"id": "D", "text": "Non-deterministic syntax"}
                    ],
                    "correct_answer": "A",
                    "explanation": f"Modularity and reusability are foundational concepts in {topic}."
                }
            ]
        }
