# Workout Plan Generator

A Streamlit app that generates personalized workout plans using the Groq LLM API. Input your fitness goals, experience level, and equipment access to receive a tailored weekly workout plan.

## Features

- **Structured Inputs**: Dropdowns for goals and experience, slider for weekly availability, multiselect for equipment
- **Personalized Plans**: Respects constraints (equipment, injuries, days per week) and generates structured, actionable plans
- **Error Handling**: Graceful error messages with detailed logging to `logs/` folder
- **Session Persistence**: Plans are stored in session state and persist across Streamlit reruns
- **Regenerate**: Get different variations of the plan without re-entering inputs
- **Download**: Export your plan as `.txt` or `.md` files
- **Safety**: Includes medical disclaimer and avoids exercises that conflict with injuries

## Setup

### Prerequisites
- Python 3.8+
- Groq API key (get one at https://console.groq.com)

### Installation

1. **Clone the repo** and navigate to the project directory:
   ```bash
   cd session2-assignment
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Create a `.env` file**:
   ```bash
   cp .env.example .env
   ```

5. **Add your Groq API key** to `.env`:
   ```
   GROQ_API_KEY=your_actual_api_key_here
   ```

### Running the App

```bash
streamlit run src/app.py
```

The app will open in your browser at `http://localhost:8501`.

## How It Works

### Input Validation
- Days per week: 1–7
- Equipment: At least one option required
- Injuries: Optional text field

### Prompt Design
The app builds a structured prompt that enforces:
1. **Constraint Respect**: Only uses specified equipment, avoids injury-problematic exercises
2. **Structured Output**: Day-by-day breakdown with Exercise | Sets × Reps | Notes format
3. **Scope**: Includes a medical disclaimer, keeps to fitness (not medical advice)

### Error Handling
- Input validation errors → friendly messages
- API failures → user-friendly fallback message + detailed logs in `logs/{date}.log`
- Empty responses → helpful error message

## Architecture

```
src/app.py                  # Streamlit UI: inputs, buttons, display, download
src/workout_generator.py    # Core logic: validation, prompt building, Groq API call, logging
logs/                        # Error logs (created automatically, one per day)
.env                         # API key (not committed to git)
```

### Key Functions

**`generate_workout_plan()`**
- Takes structured inputs (goal, experience, days, equipment, injuries)
- Returns `(plan_text, error_message)` tuple
- Type hints for all parameters and return value
- Wrapped in try/except with logging

**`build_prompt()`**
- Constructs a prompt that respects equipment, injuries, and days constraints
- Requests structured output (Day 1, Day 2, etc.)
- Includes medical disclaimer

**`validate_inputs()`**
- Checks days_per_week is in range 1–7
- Ensures at least one equipment option is selected

## Rubric Alignment

| Criteria | Coverage |
|----------|----------|
| **App runs without crashing** (20%) | Input validation + error handling prevents crashes |
| **Structured inputs** (25%) | Dropdowns, slider, multiselect, text area |
| **Prompt design** (30%) | Constraints embedded in prompt, structured format requested |
| **Error handling** (15%) | Try/except with logging, user-friendly messages |
| **Code quality** (10%) | Type hints, function separation, readable structure |

## Stretch Goals Implemented

- ✅ Regenerate button (get variations without re-entering inputs)
- ✅ Session state (plan persists across reruns)
- ✅ Download as `.txt` or `.md`
- ✅ Error logging to `logs/` folder with date-based filenames

## Logging

Errors are automatically logged to `logs/{YYYY-MM-DD}.log` with timestamps. Check this folder if something goes wrong—it contains detailed error messages that won't be shown to the user (user sees friendly fallback instead).

Example log entry:
```
2025-08-22 14:23:15 - ERROR - Failed to generate workout plan: APIError: Rate limit exceeded
```

## Example Workflows

### Basic Usage
1. Select fitness goal (e.g., "Build muscle")
2. Pick experience level (e.g., "Intermediate")
3. Set days available (e.g., 4)
4. Choose equipment (e.g., "Full gym")
5. Click "Generate Plan"
6. Download or regenerate

### With Injuries
1. Same as above, but fill in "Injuries" field: "bad knees, no overhead pressing"
2. The prompt will avoid these movements and suggest safe alternatives
3. Plan includes a medical disclaimer

### Regenerate Variations
1. After generating a plan, click "Regenerate"
2. Get a different version of the plan for the same inputs
3. Plans persist in session state; you can compare them

## Notes

- The app uses the `openai/gpt-oss-20b` model from Groq (fast, low cost)
- Session state resets when you close the browser tab (Streamlit behavior)
- Logs accumulate—clean up old logs manually if needed
- Plans are not saved to database; regenerating loses the previous plan (unless you download it)
