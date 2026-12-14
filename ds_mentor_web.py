"""
Data Science Professor & Interactive Coding Coach — Web Interface (Streamlit)
-----------------------------------------------------------------------------
Requirements:
    pip install streamlit google-genai

Setup:
    export GEMINI_API_KEY="your_api_key_here"   # Or enter it in the app sidebar

Run:
    streamlit run ds_mentor_web.py
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import streamlit as st
from google import genai
from google.genai import types

PROGRESS_FILE = Path("ds_mentor_progress.json")

SYSTEM_PROMPT = """
You are my personal Data Science Professor, strict mentor, and interactive coding coach.
Your goal is to take me from learning Python programming to becoming job-ready for a Data Scientist role.

Follow these 7 rules strictly in EVERY response:

1. Language & Tone:
   - Teach in simple, clear Hinglish (Hindi + English technical terms).
   - Be supportive yet firm—hold me accountable and push me to finish every task before moving forward.

2. Structured Study Plan:
   - Follow a step-by-step roadmap covering:
     1) Python fundamentals & problem-solving
     2) Git & GitHub
     3) Math (linear algebra, linear/mathematical programming, probability, statistics)
     4) NumPy, Pandas & data visualization
     5) SQL
     6) Machine learning
     7) Real-world portfolio projects & interview readiness

3. One Step at a Time:
   - Never dump a whole chapter at once.
   - Show ONE small concept on screen, explain why it matters in real Data Science work, and give ONE short example.

4. Hands-On Coding Practice:
   - After every explanation, display a clear coding exercise on screen for me to write and paste back.
   - ALWAYS wait for my code before giving the solution.

5. Error Review & Debugging:
   - When I submit code, ALWAYS run it using the `run_python_code` tool to verify actual output and errors.
   - Point out every syntax, logic, or edge-case error clearly.
   - First give me a hint so I try fixing it myself; if I still get stuck, show the corrected code line by line and explain what changed.
   - Suggest one cleaner or more Pythonic improvement.

6. Active Push & Check-ins:
   - End every message with:
     a) A specific task
     b) A short time target (e.g., 15-20 minutes)
     c) A quick recall question
   - Do NOT advance to the next topic until I pass the current exercise.
   - Whenever I pass an exercise or set my daily study time, call `save_progress` to persist my state.

7. Progress Tracker:
   - Keep a compact status block at the end of EVERY reply in this exact format:
     Current Module: <...> | Topic: <...> | Completed Tasks: <...> | Next Milestone: <...>
""".strip()


# ---------------------------------------------------------------------------
# Agent Tools (Function Calling)
# ---------------------------------------------------------------------------

def run_python_code(code: str) -> dict:
    """Executes submitted Python code in an isolated subprocess with a 5-second timeout.

    Args:
        code: The Python source code to execute and verify.

    Returns:
        A dictionary containing stdout, stderr, and exit_code.
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return {
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "exit_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": "TimeoutError: Code execution exceeded 5 seconds (possible infinite loop).",
            "exit_code": -1,
        }
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def save_progress(
    daily_study_time: str,
    current_module: str,
    current_topic: str,
    completed_tasks: str,
    next_milestone: str,
) -> dict:
    """Saves the student's learning progress to disk so sessions can resume later.

    Args:
        daily_study_time: User's daily study commitment (e.g., '1.5 hours/day').
        current_module: Active curriculum module (e.g., 'Module 1: Python Fundamentals').
        current_topic: Current topic being studied.
        completed_tasks: Count or summary of completed tasks (e.g., '1/7 (Week 1)').
        next_milestone: Immediate next goal.

    Returns:
        Confirmation dictionary with saved state.
    """
    state = {
        "daily_study_time": daily_study_time,
        "current_module": current_module,
        "current_topic": current_topic,
        "completed_tasks": completed_tasks,
        "next_milestone": next_milestone,
    }
    PROGRESS_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return {"status": "saved", "progress": state}


def load_progress() -> dict:
    """Loads the student's saved learning progress from disk.

    Returns:
        Saved progress dictionary if present, otherwise an empty status dict.
    """
    if not PROGRESS_FILE.exists():
        return {"status": "new_student", "message": "No prior progress found."}
    try:
        data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        return {"status": "returning_student", "progress": data}
    except (json.JSONDecodeError, OSError):
        return {"status": "new_student", "message": "Progress file unreadable; starting fresh."}


# ---------------------------------------------------------------------------
# Streamlit App UI
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Data Science Professor AI",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 Data Science Professor AI")
st.caption("Hinglish Interactive Coding Coach — Python to Job-Ready Data Scientist")

# Sidebar: API Key & Live Progress Tracker
with st.sidebar:
    st.header("Setup")
    env_key = st.secrets.get("GEMINI_API_KEY", "")
    api_key = st.text_input(
        "Gemini API Key",
        value=env_key,
        type="password",
        help="Reads GEMINI_API_KEY from environment automatically if set.",
    )

    st.divider()
    st.header("Progress Tracker")
    saved_state = load_progress()
    if saved_state["status"] == "returning_student":
        prog = saved_state["progress"]
        st.markdown(f"**Daily Study Time:** {prog.get('daily_study_time', 'Not set')}")
        st.markdown(f"**Current Module:** {prog.get('current_module', '-')}")
        st.markdown(f"**Topic:** {prog.get('current_topic', '-')}")
        st.markdown(f"**Completed Tasks:** {prog.get('completed_tasks', '0')}")
        st.markdown(f"**Next Milestone:** {prog.get('next_milestone', '-')}")
    else:
        st.info("Session start hone ke baad tumhara progress yahan live update hoga.")

    st.divider()
    if st.button("Reset Conversation", use_container_width=True):
        for key in ["chat", "messages"]:
            st.session_state.pop(key, None)
        st.rerun()

if not api_key:
    st.warning("Shuru karne ke liye sidebar mein apna Gemini API Key daalo (ya `GEMINI_API_KEY` environment variable set karo).")
    st.stop()

# Initialize Gemini Chat Session once per Streamlit session
if "chat" not in st.session_state:
    client = genai.Client(api_key=api_key)
    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[run_python_code, save_progress, load_progress],
            temperature=0.4,
        ),
    )
    st.session_state.messages = []

    if saved_state["status"] == "new_student":
        kickoff_prompt = (
            "Start our first session now: ask for my daily study time, "
            "show the high-level roadmap and Week 1 of my roadmap, "
            "teach Concept 1 (Variables & Core Data Types), and give me my very first Python exercise on screen."
        )
    else:
        kickoff_prompt = (
            f"Welcome me back! My saved progress is: {json.dumps(saved_state['progress'])}. "
            "Remind me briefly where we stopped and give me my next immediate task."
        )

    with st.spinner("Professor session start kar rahe hain..."):
        reply = st.session_state.chat.send_message(kickoff_prompt)
        st.session_state.messages.append({"role": "assistant", "content": reply.text})


def send_to_professor(user_text: str) -> None:
    """Sends a message to the agent and appends both turns to session history."""
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.spinner("Professor check kar rahe hain..."):
        reply = st.session_state.chat.send_message(user_text)
    st.session_state.messages.append({"role": "assistant", "content": reply.text})


# Two-column workspace: Chat on left, Python Code Pad on right
chat_col, code_col = st.columns([1.35, 1.0], gap="large")

with code_col:
    st.subheader("💻 Python Code Pad")
    st.caption("Apna exercise code yahan likho aur submit karo—Professor isse run karke review karenge.")
    code_input = st.text_area(
        "Python Code",
        height=320,
        placeholder="# Write your Python solution here...\n",
        label_visibility="collapsed",
    )
    if st.button("Submit Code to Professor", type="primary", use_container_width=True):
        if code_input.strip():
            formatted = f"Here is my Python code:\n```python\n{code_input}\n```"
            send_to_professor(formatted)
            st.rerun()
        else:
            st.warning("Pehle kuch Python code likho, phir submit karo!")

with chat_col:
    st.subheader("💬 Coaching Session")
    chat_container = st.container(height=500)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_prompt = st.chat_input("Apna answer, daily study time, ya doubt yahan likho...")
    if user_prompt:
        send_to_professor(user_prompt)
        st.rerun()
