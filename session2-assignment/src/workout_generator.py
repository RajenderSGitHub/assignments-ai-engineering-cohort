import os
import logging
from datetime import datetime
from typing import Optional
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

groq_client = Groq()
GROQ_MODEL = "openai/gpt-oss-20b"

SYSTEM_PROMPT = """You are an expert fitness coach. Your role is to create personalized, actionable workout plans.

CRITICAL RULES:
1. Always respect equipment constraints—never suggest equipment the user doesn't have.
2. Always avoid exercises that conflict with stated injuries or limitations.
3. Return structured output: clearly formatted with Day 1, Day 2, etc., each with specific exercises, sets, and reps.
4. Include a brief disclaimer: "This is a general fitness plan, not medical advice. Consult a healthcare provider before starting."
5. Be concise but detailed enough to follow. Each exercise should have: Exercise Name | Sets x Reps | Brief Notes."""


def setup_logging() -> logging.Logger:
    """Initialize logging to logs/ folder with date-based filenames."""
    os.makedirs("logs", exist_ok=True)
    log_file = f"logs/{datetime.now().strftime('%Y-%m-%d')}.log"

    logger = logging.getLogger("workout_generator")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler(log_file)
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


logger = setup_logging()


def validate_inputs(
    fitness_goal: str,
    experience_level: str,
    days_per_week: int,
    equipment: list[str],
    injuries: str
) -> tuple[bool, Optional[str]]:
    """Validate user inputs. Returns (is_valid, error_message)."""
    if days_per_week < 1 or days_per_week > 7:
        return False, "Days per week must be between 1 and 7."

    if not equipment:
        return False, "Please select at least one equipment option."

    return True, None


def build_prompt(
    fitness_goal: str,
    experience_level: str,
    days_per_week: int,
    equipment: list[str],
    injuries: str
) -> str:
    """Build a user message for the LLM with user-specific constraints."""
    equipment_str = ", ".join(equipment)

    prompt = f"""Generate a personalized weekly workout plan for:
- Fitness Goal: {fitness_goal}
- Experience Level: {experience_level}
- Days Available per Week: {days_per_week}
- Equipment Access: {equipment_str}
{f"- Injuries/Limitations: {injuries}" if injuries else "- No injuries reported"}

The plan must fit within {days_per_week} days. Format it as Day 1, Day 2, etc., with Exercise | Sets x Reps | Notes for each."""

    return prompt


def generate_workout_plan(
    fitness_goal: str,
    experience_level: str,
    days_per_week: int,
    equipment: list[str],
    injuries: str = ""
) -> tuple[Optional[str], Optional[str]]:
    """
    Generate a personalized workout plan using Groq API.

    Args:
        fitness_goal: User's fitness goal (e.g., "Build muscle")
        experience_level: User's fitness experience (e.g., "Beginner")
        days_per_week: Number of days available per week (1-7)
        equipment: List of available equipment
        injuries: Optional injuries or limitations

    Returns:
        Tuple of (plan_text, error_message). One will be None.
    """
    is_valid, error_msg = validate_inputs(
        fitness_goal, experience_level, days_per_week, equipment, injuries
    )
    if not is_valid:
        return None, error_msg

    try:
        prompt = build_prompt(
            fitness_goal, experience_level, days_per_week, equipment, injuries
        )

        message = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            max_tokens=2048,
            temperature=0.3,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
        )

        plan_text = message.choices[0].message.content

        if not plan_text or not plan_text.strip():
            logger.error("Empty response from Groq API")
            return None, "Generated plan was empty. Please try again."

        return plan_text, None

    except Exception as e:
        error_details = f"{type(e).__name__}: {str(e)}"
        logger.error(f"Failed to generate workout plan: {error_details}")

        user_friendly_msg = "We encountered a technical error while generating your plan. Please try again later."
        return None, user_friendly_msg
