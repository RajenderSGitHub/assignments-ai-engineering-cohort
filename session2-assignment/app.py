import streamlit as st
from workout_generator import generate_workout_plan
from datetime import datetime
from io import StringIO
from dotenv import load_dotenv

load_dotenv()


st.set_page_config(page_title="Workout Plan Generator", layout="wide")
st.title("💪 Personalized Workout Plan Generator")

if "generated_plan" not in st.session_state:
    st.session_state.generated_plan = None
if "last_inputs" not in st.session_state:
    st.session_state.last_inputs = None

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Tell Us About Yourself")

    fitness_goal = st.selectbox(
        "Fitness Goal",
        ["Build muscle", "Lose fat", "General fitness", "Improve endurance"]
    )

    experience_level = st.selectbox(
        "Experience Level",
        ["Beginner", "Intermediate", "Advanced"]
    )

    days_per_week = st.slider(
        "Days Available per Week",
        min_value=1,
        max_value=7,
        value=3,
        step=1
    )

    equipment = st.multiselect(
        "Equipment Access",
        ["No equipment", "Home dumbbells", "Full gym"],
        default=["No equipment"]
    )

    injuries = st.text_area(
        "Injuries or Limitations (Optional)",
        placeholder="e.g., bad knees, no overhead pressing",
        height=80
    )

    st.divider()

    col_generate, col_regenerate = st.columns([2, 1])

    with col_generate:
        generate_btn = st.button("🎯 Generate Plan", use_container_width=True)

    with col_regenerate:
        regenerate_btn = st.button("🔄 Regenerate", use_container_width=True)

with col2:
    st.subheader("Quick Info")
    st.info(
        f"""
        **Your Selections:**
        - Goal: {fitness_goal}
        - Level: {experience_level}
        - Days/Week: {days_per_week}
        - Equipment: {', '.join(equipment)}
        """
    )

if generate_btn:
    current_inputs = {
        "fitness_goal": fitness_goal,
        "experience_level": experience_level,
        "days_per_week": days_per_week,
        "equipment": equipment,
        "injuries": injuries
    }
    st.session_state.last_inputs = current_inputs

    with st.spinner("Generating your personalized plan..."):
        plan, error = generate_workout_plan(
            fitness_goal, experience_level, days_per_week, equipment, injuries
        )

    if error:
        st.error(f"❌ {error}")
    else:
        st.session_state.generated_plan = plan
        st.success("✅ Plan generated successfully!")

if regenerate_btn:
    if st.session_state.last_inputs is None:
        st.warning("Please generate a plan first before regenerating.")
    else:
        inputs = st.session_state.last_inputs
        with st.spinner("Generating a new variation..."):
            plan, error = generate_workout_plan(
                inputs["fitness_goal"],
                inputs["experience_level"],
                inputs["days_per_week"],
                inputs["equipment"],
                inputs["injuries"]
            )

        if error:
            st.error(f"❌ {error}")
        else:
            st.session_state.generated_plan = plan
            st.success("✅ New plan generated!")

if st.session_state.generated_plan:
    st.divider()
    st.subheader("📋 Your Workout Plan")

    st.markdown(st.session_state.generated_plan)

    st.divider()
    st.subheader("📥 Download Plan")

    col_txt, col_md = st.columns(2)

    with col_txt:
        txt_data = st.session_state.generated_plan
        st.download_button(
            label="📄 Download as .txt",
            data=txt_data,
            file_name=f"workout_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col_md:
        md_data = f"""# Personalized Workout Plan
Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Plan Details
- **Goal**: {fitness_goal}
- **Experience Level**: {experience_level}
- **Days/Week**: {days_per_week}
- **Equipment**: {', '.join(equipment)}

---

{st.session_state.generated_plan}
"""
        st.download_button(
            label="📝 Download as .md",
            data=md_data,
            file_name=f"workout_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True
        )
