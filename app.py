"""
AI Task Manager - Single File Streamlit App
Ready for Streamlit Community Cloud deployment.
"""

import streamlit as st
import json
import time
import os
import asyncio
from datetime import datetime, timedelta
from typing import Optional

try:
    from serpapi import GoogleSearch
    SERPAPI_AVAILABLE = True
except ImportError:
    SERPAPI_AVAILABLE = False

from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig, BuiltinTools
import google.antigravity.policy as policy

# ─── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Task Manager",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #1a1a3e 50%, #0d0d2b 100%);
        font-family: 'Inter', sans-serif;
        color: #e0e0f0;
    }
    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }

    .header-bar {
        background: linear-gradient(90deg, rgba(99,102,241,0.15) 0%, rgba(168,85,247,0.15) 100%);
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 16px;
        padding: 16px 24px;
        margin-bottom: 24px;
        backdrop-filter: blur(20px);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .header-bar h1 {
        margin: 0;
        font-size: 1.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .header-bar .clock {
        font-size: 1.1rem;
        font-weight: 500;
        color: #a5b4fc;
        font-variant-numeric: tabular-nums;
    }

    .glass-panel {
        background: rgba(15, 15, 35, 0.65);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 16px;
        padding: 20px;
        backdrop-filter: blur(16px);
        margin-bottom: 16px;
    }

    .weather-widget {
        background: linear-gradient(135deg, rgba(56,189,248,0.12) 0%, rgba(99,102,241,0.12) 100%);
        border: 1px solid rgba(56,189,248,0.2);
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .weather-widget .temp { font-size: 1.8rem; font-weight: 700; color: #38bdf8; }
    .weather-widget .condition { color: #94a3b8; font-size: 0.9rem; }
    .weather-widget .location-text { color: #cbd5e1; font-weight: 500; }

    .task-card {
        background: rgba(20, 20, 50, 0.6);
        border: 1px solid rgba(99, 102, 241, 0.12);
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        position: relative;
    }
    .task-card::before {
        content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; border-radius: 4px 0 0 4px;
    }
    .task-card.priority-high::before { background: linear-gradient(180deg, #f43f5e, #e11d48); }
    .task-card.priority-medium::before { background: linear-gradient(180deg, #f59e0b, #d97706); }
    .task-card.priority-low::before { background: linear-gradient(180deg, #10b981, #059669); }

    .task-title { font-weight: 600; font-size: 0.95rem; color: #e0e7ff; margin-bottom: 4px; }
    .task-time { font-size: 0.8rem; color: #818cf8; font-weight: 500; }
    .task-meta { font-size: 0.75rem; color: #6b7280; margin-top: 4px; }

    .badge {
        display: inline-block; padding: 2px 8px; border-radius: 100px;
        font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
    }
    .badge-pending { background: rgba(99,102,241,0.15); color: #818cf8; }
    .badge-in-progress { background: rgba(245,158,11,0.15); color: #fbbf24; }
    .badge-done { background: rgba(16,185,129,0.15); color: #34d399; }

    .chat-user {
        background: linear-gradient(135deg, rgba(99,102,241,0.25), rgba(129,140,248,0.15));
        border: 1px solid rgba(99,102,241,0.2); border-radius: 16px 16px 4px 16px;
        padding: 12px 16px; margin: 8px 0 8px 40px; color: #e0e7ff; font-size: 0.9rem;
    }
    .chat-assistant {
        background: rgba(20, 20, 50, 0.5);
        border: 1px solid rgba(148,163,184,0.12); border-radius: 16px 16px 16px 4px;
        padding: 12px 16px; margin: 8px 40px 8px 0; color: #cbd5e1; font-size: 0.9rem;
    }
    .chat-role { font-size: 0.7rem; font-weight: 600; text-transform: uppercase; margin-bottom: 4px; }
    .chat-role-user { color: #818cf8; } .chat-role-ai { color: #a78bfa; }

    .timeline-now {
        background: linear-gradient(90deg, rgba(244,63,94,0.4), transparent);
        border-left: 3px solid #f43f5e; padding: 6px 12px; margin: 12px 0; border-radius: 0 8px 8px 0;
        font-size: 0.8rem; color: #fda4af; font-weight: 600;
    }
    .section-header {
        font-size: 0.85rem; font-weight: 700; text-transform: uppercase; color: #6366f1;
        margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid rgba(99,102,241,0.15);
    }
    .scroll-area { max-height: 55vh; overflow-y: auto; padding-right: 8px; }
    .scroll-area::-webkit-scrollbar { width: 4px; }
    .scroll-area::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.3); border-radius: 4px; }

    .stTextInput > div > div > input, .stTextInput input, .stSelectbox > div > div, .stSelectbox [data-baseweb="select"] > div {
        background: rgba(20, 20, 55, 0.95) !important; border: 1px solid rgba(99,102,241,0.3) !important;
        border-radius: 12px !important; color: #ffffff !important;
    }
    .stTextInput label, .stSelectbox label, .stCheckbox label { color: #c7d2fe !important; }
    .stButton > button, .stFormSubmitButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important; border: none !important; border-radius: 10px !important;
        font-weight: 600 !important;
    }
    .stMarkdown, .stMarkdown p, .stText, .stAlert p { color: #e0e7ff !important; }
</style>
""", unsafe_allow_html=True)


# ─── Initialization ────────────────────────────────────────────────────────────

if "tasks" not in st.session_state:
    st.session_state.tasks = {}
if "next_id" not in st.session_state:
    st.session_state.next_id = 1
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "weather_cache" not in st.session_state:
    st.session_state.weather_cache = {}

# Allow accessing secrets either via st.secrets (Streamlit Cloud) or os.environ (Local fallback)
def get_secret(key: str) -> str:
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.environ.get(key, "")

# ─── Weather ───────────────────────────────────────────────────────────────────

def get_weather(location: Optional[str] = None) -> dict:
    api_key = get_secret("SERPAPI_KEY")
    if not api_key or not SERPAPI_AVAILABLE:
        return {"available": False, "error": "SerpAPI key not configured in secrets."}

    location = location or "auto"
    cache_key = location.lower()
    
    if cache_key in st.session_state.weather_cache:
        cached_time, cached_data = st.session_state.weather_cache[cache_key]
        if time.time() - cached_time < 1800: # 30 mins
            return cached_data

    try:
        search = GoogleSearch({"q": f"weather {location}", "api_key": api_key, "engine": "google"})
        results = search.get_dict()
        weather_result = results.get("weather_result", {})

        if weather_result:
            data = {
                "available": True,
                "location": weather_result.get("location", location),
                "temperature_f": weather_result.get("temperature"),
                "condition": weather_result.get("weather", "Unknown"),
            }
            st.session_state.weather_cache[cache_key] = (time.time(), data)
            return data
        return {"available": False, "error": "Could not parse weather."}
    except Exception as e:
        return {"available": False, "error": str(e)}

def weather_emoji(condition: str) -> str:
    c = (condition or "").lower()
    if "sun" in c or "clear" in c: return "☀️"
    if "cloud" in c or "overcast" in c: return "☁️"
    if "rain" in c or "shower" in c: return "🌧️"
    if "snow" in c: return "❄️"
    return "🌡️"


# ─── Database (Session State) ──────────────────────────────────────────────────

def db_create_task(title: str, description: str = "", start_time: str = None, end_time: str = None, priority: str = "medium", category: str = "general", is_outdoor: bool = False) -> dict:
    now = datetime.now().isoformat()
    tid = st.session_state.next_id
    st.session_state.next_id += 1
    task = {
        "id": tid, "title": title, "description": description,
        "start_time": start_time, "end_time": end_time,
        "priority": priority, "status": "pending",
        "category": category, "is_outdoor": is_outdoor,
        "created_at": now, "updated_at": now
    }
    st.session_state.tasks[tid] = task
    return task

def db_list_tasks() -> list[dict]:
    priority_order = {"high": 1, "medium": 2, "low": 3}
    tasks = sorted(
        st.session_state.tasks.values(),
        key=lambda t: (t.get("start_time") or "9999", priority_order.get(t.get("priority", "medium"), 2)),
    )
    return [t.copy() for t in tasks]

def db_update_task(task_id: int, **kwargs) -> Optional[dict]:
    task = st.session_state.tasks.get(task_id)
    if not task: return None
    for k, v in kwargs.items():
        if v is not None and k in task:
            task[k] = v
    task["updated_at"] = datetime.now().isoformat()
    return task.copy()

def db_delete_task(task_id: int) -> bool:
    return st.session_state.tasks.pop(task_id, None) is not None

# ─── Agent Tools ───────────────────────────────────────────────────────────────

async def tool_get_weather(location: str = "") -> str:
    """Get current weather conditions. Optionally specify a city name."""
    data = get_weather(location or None)
    return json.dumps(data, indent=2)

async def tool_add_task(title: str, description: str = "", start_time: str = "", end_time: str = "", priority: str = "medium", category: str = "general", is_outdoor: bool = False) -> str:
    """Add a new task to the timetable."""
    task = db_create_task(title, description, start_time or None, end_time or None, priority, category, is_outdoor)
    return json.dumps({"success": True, "task": task}, indent=2)

async def tool_list_tasks() -> str:
    """List all tasks in the timetable, sorted by time and priority."""
    tasks = db_list_tasks()
    return json.dumps({"tasks": tasks, "count": len(tasks)}, indent=2)

async def tool_update_task(task_id: int, title: str = "", description: str = "", start_time: str = "", end_time: str = "", priority: str = "", status: str = "", category: str = "", is_outdoor: bool = None) -> str:
    """Update an existing task. Only provided fields are changed."""
    kwargs = {k: v for k, v in locals().items() if k != "task_id" and v != "" and v is not None}
    task = db_update_task(task_id, **kwargs)
    if task: return json.dumps({"success": True, "task": task}, indent=2)
    return json.dumps({"success": False, "error": f"Task {task_id} not found."})

async def tool_delete_task(task_id: int) -> str:
    """Delete a task by its ID."""
    deleted = db_delete_task(task_id)
    return json.dumps({"success": deleted, "task_id": task_id})

# ─── Agent Config ──────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are an intelligent task scheduling assistant. You help users manage their
daily timetable by adding, editing, removing, and reorganizing tasks.

KEY CAPABILITIES:
1. **Task Management** – Add, update, delete, and list tasks.
2. **Weather Awareness** – Check weather before scheduling outdoor tasks.
3. **Smart Scheduling** – Avoid overlaps, organize by priority.

GUIDELINES:
- Always confirm with the user before deleting tasks.
- Use 24-hour ISO 8601 datetime strings (e.g. 2026-07-03T15:00:00).
- Be concise but friendly.
- Do NOT use file reading/writing tools, only use the provided task tools.
"""

@st.cache_resource
def get_agent_instance():
    api_key = get_secret("GEMINI_API_KEY")
    # Disable subagents and file modifications to prevent hallucinated writes
    cap = CapabilitiesConfig(
        enable_subagents=False,
        disabled_tools=[BuiltinTools.RUN_COMMAND, BuiltinTools.CREATE_FILE, BuiltinTools.EDIT_FILE]
    )
    # Start the agent using the synchronous wrapper or we use a separate async loop
    # For Streamlit (which is sync), we'll instantiate the config here.
    config = LocalAgentConfig(
        system_instructions=SYSTEM_PROMPT,
        capabilities=cap,
        api_key=api_key,
        model="gemini-3.1-flash-lite",
        tools=[tool_get_weather, tool_add_task, tool_list_tasks, tool_update_task, tool_delete_task],
        policies=[policy.allow_all()]
    )
    return config

async def run_agent_chat(message: str):
    config = get_agent_instance()
    async with Agent(config) as agent:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S (%A)")
        response = await agent.chat(f"[Current time: {now}]\n\n{message}")
        full_text = ""
        async for token in response:
            full_text += token
        return full_text

# ─── UI Helpers ────────────────────────────────────────────────────────────────

def priority_emoji(p: str) -> str: return {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(p, "⚪")
def status_badge(s: str) -> str:
    cls = {"pending": "badge-pending", "in_progress": "badge-in-progress", "done": "badge-done"}.get(s, "badge-pending")
    return f'<span class="badge {cls}">{s.replace("_", " ")}</span>'

def format_time(iso_str: str) -> str:
    if not iso_str: return ""
    try: return datetime.fromisoformat(iso_str).strftime("%I:%M %p")
    except: return iso_str

# ─── Header ────────────────────────────────────────────────────────────────────

now = datetime.now()
st.markdown(f"""
<div class="header-bar">
    <div>
        <h1>🧠 AI Task Manager</h1>
        <span style="color: #94a3b8; font-size: 0.85rem;">{now.strftime("%A, %B %d, %Y")}</span>
    </div>
    <div class="clock">🕐 {now.strftime("%I:%M %p")}</div>
</div>
""", unsafe_allow_html=True)

left_col, right_col = st.columns([2, 3], gap="large")

# ─── Left Panel: Weather & Tasks ───────────────────────────────────────────────

with left_col:
    weather = get_weather()
    if weather.get("available"):
        temp = weather.get("temperature_f", "—")
        cond = weather.get("condition", "Unknown")
        st.markdown(f"""
        <div class="weather-widget">
            <div style="font-size: 2rem;">{weather_emoji(cond)}</div>
            <div><div class="temp">{temp}°</div><div class="condition">{cond}</div></div>
            <div style="margin-left: auto; text-align: right;"><div class="location-text">📍 {weather.get('location','')}</div></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">📋 Task Timeline</div>', unsafe_allow_html=True)
    tasks = db_list_tasks()

    if tasks:
        cards_html = '<div class="scroll-area">'
        for t in tasks:
            p_class = f"priority-{t.get('priority', 'medium')}"
            time_range = f"{format_time(t.get('start_time'))}" + (f" — {format_time(t.get('end_time'))}" if t.get('end_time') else "")
            cards_html += f"""
            <div class="task-card {p_class}">
                <div class="task-title">{priority_emoji(t.get('priority',''))} {t.get('title','')} {"🌳" if t.get('is_outdoor') else ""}</div>
                <div class="task-time">{time_range}</div>
                <div class="task-meta">{status_badge(t.get('status','pending'))} <span style="margin-left: 8px;">📂 {t.get('category','')}</span></div>
            </div>
            """
        cards_html += '</div>'
        st.markdown(cards_html, unsafe_allow_html=True)
        
        st.markdown("---")
        mgmt_col1, mgmt_col2 = st.columns(2)
        with mgmt_col1:
            tid = st.selectbox("Complete", options=[t["id"] for t in tasks if t["status"] != "done"], format_func=lambda x: next(t["title"] for t in tasks if t["id"]==x))
            if st.button("✅ Done", use_container_width=True) and tid:
                db_update_task(tid, status="done")
                st.rerun()
        with mgmt_col2:
            tid_del = st.selectbox("Delete", options=[t["id"] for t in tasks], format_func=lambda x: next(t["title"] for t in tasks if t["id"]==x))
            if st.button("🗑️ Delete", use_container_width=True) and tid_del:
                db_delete_task(tid_del)
                st.rerun()
    else:
        st.info("No tasks yet. Add one below or ask the AI!")

    st.markdown('<div class="section-header" style="margin-top: 20px;">➕ Quick Add Task</div>', unsafe_allow_html=True)
    with st.form("quick_add_task", clear_on_submit=True):
        qa_title = st.text_input("Task title")
        qa_submit = st.form_submit_button("Add Task", use_container_width=True)
        if qa_submit and qa_title:
            db_create_task(qa_title)
            st.rerun()

# ─── Right Panel: Chat ─────────────────────────────────────────────────────────

with right_col:
    st.markdown('<div class="section-header">💬 AI Assistant</div>', unsafe_allow_html=True)
    
    chat_html = '<div class="scroll-area" style="max-height: 60vh;">'
    if not st.session_state.chat_history:
        chat_html += '<div class="glass-panel" style="text-align:center; padding: 40px;"><div style="font-size: 2.5rem;">🤖</div><div>Hi! I am your AI assistant.</div></div>'
    for msg in st.session_state.chat_history:
        content = msg.get("content", "").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
        if msg.get("role") == "user":
            chat_html += f'<div class="chat-user"><div class="chat-role chat-role-user">👤 You</div>{content}</div>'
        else:
            chat_html += f'<div class="chat-assistant"><div class="chat-role chat-role-ai">🤖 AI Assistant</div>{content}</div>'
    chat_html += '</div>'
    st.markdown(chat_html, unsafe_allow_html=True)

    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Message", label_visibility="collapsed")
        if st.form_submit_button("Send 🚀", use_container_width=True) and user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            # Run async chat
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                reply = loop.run_until_complete(run_agent_chat(user_input))
                loop.close()
            except Exception as e:
                reply = f"⚠️ Error: {str(e)}"
            st.session_state.chat_history.append({"role": "assistant", "content": reply})
            st.rerun()
    
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
