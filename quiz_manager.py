
from ai_service import (
    generate_quiz,
    generate_learning_feedback,
)


def create_quiz(subject, topic, level, num_questions=5):
    """Generate a topic-based quiz."""
    return generate_quiz(
        subject=subject,
        topic=topic,
        level=level,
        num_questions=num_questions,
    )


def evaluate_quiz(quiz, submitted_answers):
    """
    Score the quiz in Python.

    submitted_answers is a dictionary such as:
    {0: "A", 1: "C", 2: "B"}
    """
    questions = quiz.get("questions", [])

    if not questions:
        raise ValueError("The quiz contains no questions.")

    score = 0
    results = []

    for index, question in enumerate(questions):
        correct_answer = question["correct_answer"]
        submitted = submitted_answers.get(index)

        is_correct = submitted == correct_answer

        if is_correct:
            score += 1

        results.append({
            "question": question["question"],
            "submitted_answer": submitted,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": question["explanation"],
        })

    total = len(questions)
    percentage = round(score / total * 100)

    if percentage < 60:
        recommendation_type = "Revise this topic"
    elif percentage < 80:
        recommendation_type = "Practice this topic again"
    else:
        recommendation_type = "Try the next topic or harder practice"

    return {
        "score": score,
        "total": total,
        "percentage": percentage,
        "results": results,
        "recommendation_type": recommendation_type,
    }


def get_personalized_feedback(subject, topic, level, result):
    """Generate recommendations using the calculated quiz score."""
    return generate_learning_feedback(
        subject=subject,
        topic=topic,
        score=result["score"],
        total_questions=result["total"],
        level=level,
    )
