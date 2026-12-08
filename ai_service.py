
import json
import os
import re

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"


class AIServiceError(Exception):
    """Raised when the AI service cannot produce valid output."""


def get_client():
    """Create a Groq client using the local environment key."""
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise AIServiceError(
            "Groq API key is missing. Check your .env file."
        )

    return Groq(api_key=api_key, timeout=60.0, max_retries=2)


def _generate_json(system_prompt, user_prompt):
    """Request JSON from Groq and validate the response."""
    try:
        client = get_client()

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content

        if not content:
            raise AIServiceError("The AI returned an empty response.")

        # Remove Markdown fences if a model includes them.
        content = content.strip()
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)

        result = json.loads(content)

        if not isinstance(result, dict):
            raise AIServiceError(
                "The AI response must be a JSON object."
            )

        return result

    except AIServiceError:
        raise
    except json.JSONDecodeError as exc:
        raise AIServiceError(
            "The AI returned invalid JSON. Please try again."
        ) from exc
    except Exception as exc:
        raise AIServiceError(
            f"Groq request failed: {exc}"
        ) from exc


def generate_study_plan(
    subject,
    goal,
    level,
    duration_days,
    daily_minutes,
):
    """Generate and validate a personalized learning plan."""

    if not subject.strip() or not goal.strip():
        raise ValueError("Subject and learning goal are required.")

    if not 1 <= duration_days <= 365:
        raise ValueError("Duration must be between 1 and 365 days.")

    if not 5 <= daily_minutes <= 600:
        raise ValueError("Daily study time must be 5–600 minutes.")

    system_prompt = """
You are an expert personalized learning coach.

Create a practical study plan tailored to the learner.
Return only a valid JSON object using this structure:

{
  "title": "A suitable plan title",
  "subject": "Subject name",
  "goal": "Learner's goal",
  "level": "Learner's level",
  "duration_days": 7,
  "daily_minutes": 45,
  "days": [
    {
      "day": 1,
      "topic": "Topic name",
      "objectives": ["Objective 1", "Objective 2"],
      "estimated_minutes": 45,
      "activities": ["Activity 1", "Activity 2"],
      "practice_task": "A practical task",
      "status": "Pending"
    }
  ]
}

Rules:
- Produce exactly duration_days entries in the days array.
- Number days consecutively starting at 1.
- Keep each day's total estimated time within daily_minutes.
- Match topics and explanations to the learner's level and goal.
- Arrange topics in a sensible learning order.
- Include hands-on exercises and revision where appropriate.
- Do not claim that the learner has completed any topic.
- Use valid JSON with no Markdown or extra text.
"""

    user_prompt = f"""
Create the personalized plan using these learner details:

Subject: {subject.strip()}
Goal: {goal.strip()}
Current knowledge level: {level}
Duration in days: {duration_days}
Available study time per day: {daily_minutes} minutes

Return the complete JSON study plan.
"""

    result = _generate_json(system_prompt, user_prompt)
    days = result.get("days")

    if not isinstance(days, list) or len(days) != duration_days:
        raise AIServiceError(
            f"The plan must contain exactly {duration_days} days."
        )

    for index, day in enumerate(days, start=1):
        if not isinstance(day, dict):
            raise AIServiceError("A study-plan day is invalid.")

        if day.get("day") != index:
            raise AIServiceError(
                "Study-plan days must be numbered consecutively."
            )

        if not isinstance(day.get("topic"), str) or not day["topic"].strip():
            raise AIServiceError("A study-plan topic is missing.")

        if not isinstance(day.get("objectives"), list):
            raise AIServiceError("Study-plan objectives are invalid.")

        if not isinstance(day.get("activities"), list):
            raise AIServiceError("Study-plan activities are invalid.")

        minutes = day.get("estimated_minutes")

        if (
            not isinstance(minutes, int)
            or isinstance(minutes, bool)
            or not 1 <= minutes <= daily_minutes
        ):
            raise AIServiceError(
                f"Day {index} has an invalid estimated duration."
            )

        day["status"] = "Pending"

    result["subject"] = subject.strip()
    result["goal"] = goal.strip()
    result["level"] = level
    result["duration_days"] = duration_days
    result["daily_minutes"] = daily_minutes

    return result


def generate_quiz(subject, topic, level, num_questions=5):
    """Generate a topic-based multiple-choice quiz."""

    if not subject.strip() or not topic.strip():
        raise ValueError("Subject and topic are required.")

    if not 1 <= num_questions <= 10:
        raise ValueError("Choose between 1 and 10 questions.")

    system_prompt = """
You are an educational quiz creator.

Return a valid JSON object in this structure:

{
  "topic": "Topic name",
  "questions": [
    {
      "question": "Question text",
      "options": {
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
      },
      "correct_answer": "A",
      "explanation": "Why the answer is correct"
    }
  ]
}

Rules:
- Questions must be appropriate for the learner's level.
- Each question must have exactly four distinct options.
- correct_answer must be A, B, C, or D.
- Ensure exactly one correct answer per question.
- Explanations must be clear and educational.
- Avoid duplicate questions.
- Return JSON only, without Markdown.
"""

    user_prompt = f"""
Subject: {subject.strip()}
Topic: {topic.strip()}
Learner level: {level}
Number of questions: {num_questions}

Generate a useful practice quiz.
"""

    result = _generate_json(system_prompt, user_prompt)
    questions = result.get("questions")

    if not isinstance(questions, list) or len(questions) != num_questions:
        raise AIServiceError(
            f"The quiz must contain exactly {num_questions} questions."
        )

    for question in questions:
        if not isinstance(question, dict):
            raise AIServiceError("A quiz question is invalid.")

        if not isinstance(question.get("question"), str):
            raise AIServiceError("A question's text is missing.")

        options = question.get("options")

        if not isinstance(options, dict) or set(options.keys()) != {
            "A", "B", "C", "D"
        }:
            raise AIServiceError(
                "Each question must have options A, B, C, and D."
            )

        if not all(
            isinstance(options[key], str) and options[key].strip()
            for key in ("A", "B", "C", "D")
        ):
            raise AIServiceError("A quiz option is invalid.")

        if len(set(options.values())) != 4:
            raise AIServiceError("Quiz options must be distinct.")

        if question.get("correct_answer") not in {"A", "B", "C", "D"}:
            raise AIServiceError("A correct answer is invalid.")

        if not isinstance(question.get("explanation"), str):
            raise AIServiceError("A question explanation is missing.")

    result["topic"] = topic.strip()
    result["questions"] = questions

    return result


def generate_learning_feedback(
    subject, topic, score, total_questions, level
):
    """Generate learning advice from a Python-calculated score."""

    if total_questions <= 0 or not 0 <= score <= total_questions:
        raise ValueError("The quiz score is invalid.")

    percentage = round(score / total_questions * 100)

    system_prompt = """
You are a supportive learning coach.

Return a JSON object with these fields:
{
  "summary": "Short performance summary",
  "recommendation": "Specific next learning activity",
  "next_action": "Revise, practice, or continue",
  "reason": "Why this action is appropriate"
}

Base your advice on the supplied quiz score.
A single short quiz cannot prove mastery.
Return valid JSON only.
"""

    user_prompt = f"""
Subject: {subject}
Topic: {topic}
Learner level: {level}
Score: {score}/{total_questions}
Percentage: {percentage}%

Recommend revision when performance is weak and further practice
or progression when performance is strong.
Do not recalculate or change the supplied score.
"""

    result = _generate_json(system_prompt, user_prompt)

    for field in ("summary", "recommendation", "next_action", "reason"):
        if not isinstance(result.get(field), str) or not result[field].strip():
            raise AIServiceError(
                f"The AI feedback is missing a valid {field}."
            )

    return result
