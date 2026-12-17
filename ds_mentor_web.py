import streamlit as st
st.set_page_config(page_title="Data Science Professor AI", page_icon="🦉", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&display=swap');

/* पूरे ऐप का फॉन्ट और साफ बैकग्राउंड */
html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif !important;
}
.stApp {
    background-color: #F7F9FA;
}

/* साइडबार का रंग और बॉर्डर */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 2px solid #E5E5E5;
}

/* Duolingo स्टाइल 3D ग्रीन बटन */
div.stButton > button {
    background-color: #58CC02 !important;
    color: #FFFFFF !important;
    font-weight: 800 !important;
    font-size: 16px !important;
    border: none !important;
    border-bottom: 4px solid #46A302 !important;
    border-radius: 14px !important;
    padding: 0.55rem 1.2rem !important;
    transition: all 0.1s ease !important;
}
div.stButton > button:hover {
    background-color: #61E002 !important;
    border-bottom: 4px solid #46A302 !important;
}
div.stButton > button:active {
    transform: translateY(3px) !important;
    border-bottom: 1px solid #46A302 !important;
}

/* चैट मैसेज को कार्ड जैसा लुक देना */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border: 2px solid #E5E5E5;
    border-radius: 16px;
    padding: 12px 16px;
    margin-bottom: 10px;
    box-shadow: 0 2px 0 #E5E5E5;
}

/* Python Code Pad का बॉक्स */
textarea {
    background-color: #1E293B !important;
    color: #F8FAFC !important;
    border: 3px solid #1CB0F6 !important;
    border-radius: 14px !important;
    font-family: monospace !important;
    font-size: 15px !important;
}

/* Duolingo टॉप स्टेट्स कार्ड्स */
.duo-badge {
    background: #FFFFFF;
    border: 2px solid #E5E5E5;
    border-bottom: 4px solid #E5E5E5;
    border-radius: 16px;
    padding: 10px 14px;
    text-align: center;
    font-weight: 800;
    font-size: 18px;
}

/* ग्रीन प्रोग्रेस बार */
.stProgress > div > div > div > div {
    background-color: #58CC02 !important;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)



import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import date, timedelta

from google import genai
from google.genai import types

PROGRESS_FILE = Path("ds_mentor_progress.json")
def load_progress():
    if PROGRESS_FILE.exists():
        try:
            return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}

def save_progress(data):
    PROGRESS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

def sync_daily_streak(data):
    today = date.today().isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    last_active = data.get("last_active")

    if last_active == today:
        streak = data.get("streak", 1)
    elif last_active == yesterday:
        streak = data.get("streak", 0) + 1
        data["last_active"] = today
        data["streak"] = streak
        save_progress(data)
    else:
        streak = 1
        data["last_active"] = today
        data["streak"] = streak
        save_progress(data)

    return streak
def get_level(xp):
    if xp < 100:
        return "Python Novice"
    elif xp < 250:
        return "Python Explorer"
    elif xp < 500:
        return "Data Apprentice"
    elif xp < 1000:
        return "ML Builder"
    else:
        return "Data Scientist Pro"

def add_xp(amount=20):
    old_level = get_level(st.session_state.xp)
    st.session_state.xp += amount
    new_level = get_level(st.session_state.xp)

    progress_data = load_progress()
    progress_data["xp"] = st.session_state.xp
    progress_data["streak"] = st.session_state.streak
    progress_data["last_active"] = date.today().isoformat()
    save_progress(progress_data)

    if new_level != old_level:
        st.session_state.xp_notification = {
            "message": f"🏆 Level Up! Ab aap {new_level} ban gayi hain!",
            "balloons": True,
        }
    else:
        st.session_state.xp_notification = {
            "message": f"⚡ +{amount} XP mil gaye!",
            "balloons": True,
        }
# JSON se XP aur Streak load karein
progress_data = load_progress()

if "xp" not in st.session_state:
    st.session_state.xp = progress_data.get("xp", 0)
if "streak" not in st.session_state:
    st.session_state.streak = sync_daily_streak(progress_data)

c1, c2, c3, c4 = st.columns([1, 1, 1, 1.2])
with c1:
    st.markdown(f'<div class="duo-badge" style="color:#FF9600;">🔥 {st.session_state.streak} Day Streak</div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="duo-badge" style="color:#FFC800;">⚡ {st.session_state.xp} XP</div>', unsafe_allow_html=True)
with c3:
    st.markdown('<div class="duo-badge" style="color:#1CB0F6;">🏆 ')
    current_level = get_level(st.session_state.xp)
    st.markdown(f'<div class="duo-badge" style="color:#1CB0F6;">🏆 {current_level}</div>', unsafe_allow_html=True)
with c4:
    if st.button("🎉 +20 XP (Complete Task)"):
        add_xp(20)
        st.rerun()

st.caption(f"Daily Goal Progress: {st.session_state.xp} / 200 XP")
st.progress(min(st.session_state.xp / 200, 1.0))
st.divider()
if st.session_state.get("xp_notification"):
    notif = st.session_state.pop("xp_notification")
    st.toast(notif["message"])
    if notif.get("balloons"):
        st.balloons()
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
8. Jab bhi student apna coding task ya exercise bilkul sahi complete kar le, toh apne reply ke bilkul end mein [TASK_COMPLETE] zaroor likho. Agar code galat hai ya adhoora hai, toh yeh tag mat likho.     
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
     if "chat_started" not in st.session_state:
        try:
            reply = st.session_state.chat.send_message(kickoff_prompt)
            st.session_state.chat_started = True
            st.session_state.messages.append({"role": "assistant", "content": reply.text})
        except Exception as e:
            st.warning("⚠️ Gemini server abhi thoda busy hai. Niche button daba kar dobara try karein.")
            if st.button("🔄 Retry Session"):
                st.rerun()


def send_to_professor(user_text: str) -> None:
    with st.spinner("Professor jawab soch rahe hain..."):
        try:
            reply = st.session_state.chat.send_message(user_text)
            ai_reply = reply.text
            if "[TASK_COMPLETE]" in ai_reply:
                ai_reply = ai_reply.replace("[TASK_COMPLETE]", "").strip()
                add_xp(20)
            st.session_state.messages.append({"role": "user", "content": user_text})
            st.session_state.messages.append({"role": "assistant", "content": ai_reply})
        except Exception as e:
            st.warning("⚠️ Gemini server abhi thoda busy hai. Kripya apna message dobara bhejein.")
        
    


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
