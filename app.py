
import streamlit as st
from dotenv import load_dotenv

from database import (
    init_db,
    save_learner,
    save_study_plan,
    get_latest_plan,
    save_quiz_attempt,
    get_quiz_history,
    get_topic_progress,
    get_learners,
)

from learning_plan import create_learning_plan, get_plan_topics
from quiz_manager import (
    create_quiz,
    evaluate_quiz,
    get_personalized_feedback,
)
from ai_service import AIServiceError

load_dotenv()
init_db()

st.set_page_config(
    page_title="AI Personalized Learning Coach",
    page_icon="🎓",
    layout="wide",
)
# Load the custom website theme
with open("style.css", "r", encoding="utf-8") as css_file:
    st.markdown(
        f"<style>{css_file.read()}</style>",
        unsafe_allow_html=True,
    )

# Session state
defaults = {
    "learner_id": None,
    "plan": None,
    "quiz": None,
    "quiz_topic": None,
    "quiz_result": None,
    "quiz_feedback": None,
    "quiz_saved": False,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# Page heading
st.title("🎓 AI Personalized Learning Coach")
st.write(
    "Your personal AI study assistant. Create a learning plan, "
    "practice with quizzes, and track your progress."
)

st.divider()

# Modern website hero section
st.markdown(
    """
    <section class="hero-banner">
        <div class="hero-eyebrow">✦ YOUR PERSONAL AI LEARNING SPACE</div>
        <h1>Learn smarter.<br>Grow every day.</h1>
        <p>
            Your goals, your pace, your personalized AI learning journey.
            Build skills, practice with smart quizzes, and celebrate your progress.
        </p>
    </section>
    """,
    unsafe_allow_html=True,
)

# Feature cards
feature1, feature2, feature3 = st.columns(3)

with feature1:
    with st.container(border=True):
        st.markdown("### 📚")
        st.markdown("**Personalized plans**")
        st.caption("Study schedules designed around your goals.")

with feature2:
    with st.container(border=True):
        st.markdown("### 🧠")
        st.markdown("**AI-powered quizzes**")
        st.caption("Practice topics and understand your mistakes.")

with feature3:
    with st.container(border=True):
        st.markdown("### 📈")
        st.markdown("**Track your growth**")
        st.caption("Review your scores and discover weak topics.")

st.divider()
# Sidebar navigation
page = st.sidebar.radio(
    "Navigation",
    [
        "Learner Setup",
        "My Study Plan",
        "Practice Quiz",
        "Progress Dashboard",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Powered by Python, Streamlit, SQLite, and Groq AI")


def load_current_plan():
    """Load the latest saved plan for the active learner."""
    learner_id = st.session_state.learner_id

    if learner_id is None:
        return None

    try:
        saved = get_latest_plan(learner_id)
        if saved:
            return saved.get("plan")
    except Exception as exc:
        st.error(f"Could not load the saved plan: {exc}")

    return None


# --------------------------------------------------
# PAGE 1: LEARNER SETUP
# --------------------------------------------------
if page == "Learner Setup":
    st.header("📝 Create Your Learning Profile")
    st.write("Tell the AI what you want to learn.")

    with st.form("learner_setup_form"):
        subject = st.text_input(
            "Subject you want to learn",
            placeholder="Example: Python Programming",
        )

        goal = st.text_area(
            "Your learning goal",
            placeholder="Example: Learn Python basics and build projects.",
        )

        level = st.selectbox(
            "Your current skill level",
            ["Beginner", "Intermediate", "Advanced"],
        )

        col1, col2 = st.columns(2)

        with col1:
            duration_days = st.number_input(
                "Learning duration (days)",
                min_value=1,
                max_value=90,
                value=7,
                step=1,
            )

        with col2:
            daily_minutes = st.number_input(
                "Daily study time (minutes)",
                min_value=15,
                max_value=480,
                value=60,
                step=15,
            )

        submitted = st.form_submit_button(
            "✨ Generate My Learning Plan",
            use_container_width=True,
        )

    if submitted:
        if not subject.strip() or not goal.strip():
            st.warning("Please enter both a subject and a learning goal.")
        else:
            try:
                with st.spinner(
                    "Generating your personalized learning plan..."
                ):
                    new_plan = create_learning_plan(
                        subject=subject.strip(),
                        goal=goal.strip(),
                        level=level,
                        duration_days=int(duration_days),
                        daily_minutes=int(daily_minutes),
                    )

                    new_learner_id = save_learner(
                        subject.strip(),
                        goal.strip(),
                        level,
                        int(duration_days),
                        int(daily_minutes),
                    )

                    save_study_plan(new_learner_id, new_plan)

                st.session_state.learner_id = new_learner_id
                st.session_state.plan = new_plan
                st.session_state.quiz = None
                st.session_state.quiz_topic = None
                st.session_state.quiz_result = None
                st.session_state.quiz_feedback = None
                st.session_state.quiz_saved = False

                st.success("Your personalized learning plan is ready!")
                st.info("Open **My Study Plan** in the sidebar to view it.")

            except AIServiceError as exc:
                st.error(f"AI service error: {exc}")
            except Exception as exc:
                st.error(f"Something went wrong: {exc}")


# --------------------------------------------------
# PAGE 2: MY STUDY PLAN
# --------------------------------------------------
elif page == "My Study Plan":
    st.header("📚 My Study Plan")

    if st.session_state.plan is None:
        st.session_state.plan = load_current_plan()

    plan = st.session_state.plan

    if not plan:
        st.info(
            "You haven't created a study plan yet. "
            "Open Learner Setup and generate your first plan."
        )
    else:
        days = plan.get("days", [])

        st.success(f"Your plan contains {len(days)} study days.")

        for day in days:
            with st.container(border=True):
                st.subheader(
                    f"Day {day.get('day', '?')}: "
                    f"{day.get('topic', 'Untitled topic')}"
                )

                st.write(
                    f"**Estimated time:** "
                    f"{day.get('estimated_minutes', 0)} minutes"
                )

                objectives = day.get("objectives", [])
                st.write("**Learning objectives**")

                if isinstance(objectives, list):
                    for objective in objectives:
                        st.write(f"- {objective}")
                else:
                    st.write(objectives)

                activities = day.get("activities", [])
                st.write("**Learning activities**")

                if isinstance(activities, list):
                    for activity in activities:
                        st.write(f"- {activity}")
                else:
                    st.write(activities)

                st.caption(
                    f"Status: {day.get('status', 'Pending')}"
                )

        st.divider()
        st.write("**Ready to practice?**")
        st.write(
            "Open Practice Quiz, choose a topic, and test your understanding."
        )


# --------------------------------------------------
# PAGE 3: PRACTICE QUIZ
# --------------------------------------------------
elif page == "Practice Quiz":
    st.header("🧠 Practice Quiz")
    st.write(
        "Generate five multiple-choice questions and receive "
        "feedback based on your answers."
    )

    if st.session_state.plan is None:
        st.session_state.plan = load_current_plan()

    plan = st.session_state.plan

    if not plan:
        st.info("Create a learning plan first in Learner Setup.")
    else:
        topics = get_plan_topics(plan)

        if not topics:
            st.warning("No topics were found in your learning plan.")
        else:
            selected_topic = st.selectbox(
                "Choose a topic",
                topics,
                key="selected_quiz_topic",
            )

            if st.button("Generate Quiz", use_container_width=True):
                try:
                    with st.spinner("Preparing your quiz..."):
                        quiz = create_quiz(
                            subject=plan.get("subject", "General"),
                            topic=selected_topic,
                            level=plan.get("level", "Beginner"),
                            num_questions=5,
                        )

                    st.session_state.quiz = quiz
                    st.session_state.quiz_topic = selected_topic
                    st.session_state.quiz_result = None
                    st.session_state.quiz_feedback = None
                    st.session_state.quiz_saved = False

                    st.success("Quiz generated successfully!")

                except AIServiceError as exc:
                    st.error(f"Could not generate the quiz: {exc}")
                except Exception as exc:
                    st.error(f"Unexpected error: {exc}")

            quiz = st.session_state.quiz

            if quiz and st.session_state.quiz_topic:
                if st.session_state.quiz_topic != selected_topic:
                    st.info(
                        "You selected a different topic. "
                        "Click Generate Quiz to create a quiz for it."
                    )
                else:
                    questions = quiz.get("questions", [])

                    if not questions:
                        st.warning("The generated quiz has no questions.")
                    else:
                        st.subheader(
                            f"Quiz: {st.session_state.quiz_topic}"
                        )

                        with st.form("quiz_answer_form"):
                            answers = {}

                            for index, question in enumerate(questions):
                                st.markdown(
                                    f"**Question {index + 1}: "
                                    f"{question['question']}**"
                                )

                                options = question.get("options", {})

                                if isinstance(options, dict):
                                    option_labels = [
                                        f"{letter}. {options.get(letter, '')}"
                                        for letter in ["A", "B", "C", "D"]
                                    ]
                                else:
                                    option_labels = [
                                        f"{letter}. {option}"
                                        for letter, option in zip(
                                            ["A", "B", "C", "D"],
                                            options,
                                        )
                                    ]

                                selected = st.radio(
                                    "Choose your answer",
                                    ["Not answered"] + option_labels,
                                    key=f"quiz_{index}_{st.session_state.quiz_topic}",
                                    index=0,
                                    label_visibility="collapsed",
                                )

                                if selected != "Not answered":
                                    answers[index] = selected[0]

                                st.write("")

                            submitted_quiz = st.form_submit_button(
                                "Submit Answers",
                                use_container_width=True,
                            )

                        if submitted_quiz:
                            try:
                                result = evaluate_quiz(quiz, answers)

                                feedback = get_personalized_feedback(
                                    subject=plan.get(
                                        "subject", "General"
                                    ),
                                    topic=st.session_state.quiz_topic,
                                    level=plan.get("level", "Beginner"),
                                    result=result,
                                )

                                st.session_state.quiz_result = result
                                st.session_state.quiz_feedback = feedback

                                if not st.session_state.quiz_saved:
                                    save_quiz_attempt(
                                        st.session_state.learner_id,
                                        st.session_state.quiz_topic,
                                        result["score"],
                                        result["total"],
                                        answers,
                                        feedback,
                                    )
                                    st.session_state.quiz_saved = True

                            except AIServiceError as exc:
                                st.error(
                                    f"Could not generate feedback: {exc}"
                                )
                            except Exception as exc:
                                st.error(
                                    f"Could not evaluate or save the quiz: {exc}"
                                )

                    result = st.session_state.quiz_result
                    feedback = st.session_state.quiz_feedback

                    if result:
                        st.divider()
                        st.subheader("📊 Your Results")

                        col1, col2, col3 = st.columns(3)
                        col1.metric(
                            "Correct answers",
                            f"{result['score']} / {result['total']}",
                        )
                        col2.metric(
                            "Percentage",
                            f"{result['percentage']}%",
                        )
                        col3.metric(
                            "Recommendation",
                            result["recommendation_type"],
                        )

                        for index, item in enumerate(result["results"]):
                            with st.container(border=True):
                                st.write(
                                    f"**Question {index + 1}:** "
                                    f"{item['question']}"
                                )

                                if item["is_correct"]:
                                    st.success("Correct answer!")
                                else:
                                    st.error("Incorrect answer.")

                                st.write(
                                    f"Your answer: "
                                    f"{item['submitted_answer'] or 'Not answered'}"
                                )
                                st.write(
                                    f"Correct answer: "
                                    f"{item['correct_answer']}"
                                )
                                st.write(
                                    f"Explanation: {item['explanation']}"
                                )

                        if feedback:
                            st.subheader("💡 Personalized Feedback")
                            st.write(
                                feedback.get("summary", "")
                            )
                            st.write(
                                "**Recommendation:** "
                                + feedback.get("recommendation", "")
                            )
                            st.write(
                                "**Next action:** "
                                + feedback.get("next_action", "")
                            )
                            st.caption(
                                feedback.get("reason", "")
                            )


# --------------------------------------------------
# PAGE 4: PROGRESS DASHBOARD
# --------------------------------------------------
elif page == "Progress Dashboard":
    st.header("📈 Progress Dashboard")

    learners = get_learners()

    if not learners:
        st.info(
            "No learner profiles found yet. Create a learning plan first."
        )
    else:
        learner_ids = [
            item["id"] for item in learners
        ]

        current_id = st.session_state.learner_id

        if current_id not in learner_ids:
            current_id = learner_ids[-1]

        selected_id = st.selectbox(
            "Select a learner profile",
            learner_ids,
            index=learner_ids.index(current_id),
            format_func=lambda learner_id: next(
                (
                    f"{item.get('subject', 'Learning')} "
                    f"(Profile {item['id']})"
                    for item in learners
                    if item["id"] == learner_id
                ),
                f"Profile {learner_id}",
            ),
        )

        if selected_id != st.session_state.learner_id:
            st.session_state.learner_id = selected_id
            st.session_state.plan = None
            st.session_state.quiz = None
            st.session_state.quiz_result = None
            st.session_state.quiz_feedback = None
            st.session_state.quiz_saved = False

        history = get_quiz_history(selected_id)
        progress = get_topic_progress(selected_id)

        total_attempts = len(history)
        total_questions = sum(
            item.get("total_questions", 0)
            for item in history
        )
        total_correct = sum(
            item.get("score", 0)
            for item in history
        )

        average_score = (
            round(total_correct / total_questions * 100)
            if total_questions
            else 0
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Quiz attempts", total_attempts)
        col2.metric("Questions answered", total_questions)
        col3.metric("Overall accuracy", f"{average_score}%")

        st.divider()
        st.subheader("Topic Progress")

        if progress:
            st.dataframe(progress, use_container_width=True)
        else:
            st.info(
                "Topic progress will appear here after you complete a quiz."
            )

        st.subheader("Quiz History")

        if history:
            st.dataframe(history, use_container_width=True)
        else:
            st.info("No quiz attempts have been saved yet.")

        st.caption(
            "Your learner profiles, study plans, quiz attempts, "
            "and topic progress are stored in SQLite."
        )
