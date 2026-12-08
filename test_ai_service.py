
from database import init_db
from ai_service import (
    generate_study_plan,
    generate_quiz,
    generate_learning_feedback,
    AIServiceError,
)

init_db()

try:
    print("Generating a 3-day learning plan...")

    plan = generate_study_plan(
        subject="Python",
        goal="Learn Python fundamentals",
        level="Beginner",
        duration_days=3,
        daily_minutes=30,
    )

    print("\nPLAN SUCCESS!")
    for day in plan["days"]:
        print(f"Day {day['day']}: {day['topic']}")

    print("\nGenerating a practice quiz...")

    quiz = generate_quiz(
        subject="Python",
        topic=plan["days"][0]["topic"],
        level="Beginner",
        num_questions=5,
    )

    print("QUIZ SUCCESS!")
    print("Number of questions:", len(quiz["questions"]))

    print("\nGenerating learning feedback...")

    feedback = generate_learning_feedback(
        subject="Python",
        topic=quiz["topic"],
        score=2,
        total_questions=5,
        level="Beginner",
    )

    print("FEEDBACK SUCCESS!")
    print(feedback["recommendation"])

except (AIServiceError, ValueError) as exc:
    print("\nTEST FAILED:", exc)
