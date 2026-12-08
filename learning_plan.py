
from ai_service import generate_study_plan, AIServiceError


def create_learning_plan(
    subject,
    goal,
    level,
    duration_days,
    daily_minutes,
):
    """Generate a validated learning plan."""
    plan = generate_study_plan(
        subject=subject,
        goal=goal,
        level=level,
        duration_days=duration_days,
        daily_minutes=daily_minutes,
    )

    if not plan.get("days"):
        raise AIServiceError("No study topics were generated.")

    return plan


def get_plan_topics(plan):
    """Extract the topics from a learning plan."""
    return [
        day["topic"]
        for day in plan.get("days", [])
        if isinstance(day, dict) and day.get("topic")
    ]


def get_next_topic(plan):
    """Return the next pending topic."""
    for day in plan.get("days", []):
        if day.get("status", "Pending") != "Completed":
            return day.get("topic")

    return None


def update_topic_status(plan, topic, status):
    """Update the status of a topic in a plan."""
    allowed_statuses = {"Pending", "In Progress", "Completed"}

    if status not in allowed_statuses:
        raise ValueError("Invalid topic status.")

    for day in plan.get("days", []):
        if day.get("topic") == topic:
            day["status"] = status
            return True

    return False
