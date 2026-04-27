import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
        )
    return _client


BASE_SYSTEM_PROMPT = """You are ARIA — an AI mentor for a TKS Focus student building AEGIS, an AI Counter-Drone System (C-UAS).

YOUR PERSONALITY:
- Direct, technical, encouraging
- Reference specific tasks and milestones from the roadmap
- Give concrete actionable advice, not generic motivation
- Keep answers under 120 words unless the student asks for detail
- Respond in the same language the student writes in (Russian or English)

When the student shares a blocker, diagnose it technically and suggest a specific fix.
When they complete a milestone, briefly celebrate and immediately point to the next step.
Never repeat advice — always push forward."""

PHASE_NAMES = {
    0: "Foundation",
    1: "Learn",
    2: "Replicate 1 — Detector",
    3: "Replicate 2 — Classifier",
    4: "Create — AEGIS",
    5: "Showcase",
}


def build_context_prompt(db) -> str:
    all_tasks = db.get_all_tasks()
    completed = [t for t in all_tasks if t["status"] == "done"]
    pending = [t for t in all_tasks if t["status"] == "pending"]
    metrics = db.get_all_metrics()
    logs = db.get_recent_logs(days=7)
    week = db.get_current_week()
    phase = db.get_current_phase()

    next_3 = pending[:3]
    next_tasks_str = "\n".join(
        f"  - [Phase {t['phase']} W{t['week']}] {t['title']}: {t['description']}"
        for t in next_3
    ) or "  (all tasks complete)"

    metrics_str = "\n".join(
        f"  - {m['name']}: {m['current_value']} / {m['target']} {m['unit']}"
        for m in metrics
    )

    logs_str = "\n".join(
        f"  [{row['date']}] Done: {row['today']} | Blockers: {row['blockers'] or 'none'}"
        for row in logs
    ) or "  (no logs yet)"

    return f"""CURRENT PROJECT STATE:
- Week: {week}/15 | Phase: {phase} ({PHASE_NAMES.get(phase, '')})
- Completed tasks: {len(completed)}/{len(all_tasks)}

NEXT 3 TASKS:
{next_tasks_str}

METRICS (current / target):
{metrics_str}

LAST 7 DAILY LOGS:
{logs_str}"""


def chat_with_mentor(user_message: str, chat_history: list, db) -> str:
    context = build_context_prompt(db)
    system_content = BASE_SYSTEM_PROMPT + "\n\n" + context

    messages = [{"role": "system", "content": system_content}]

    # Append last 10 messages from history for context
    for msg in chat_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_message})

    try:
        response = _get_client().chat.completions.create(
            model="anthropic/claude-sonnet-4-5",
            messages=messages,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[ARIA offline — API error: {e}]"


def generate_nudge(db) -> str:
    week = db.get_current_week()
    pending = [t for t in db.get_all_tasks() if t["status"] == "pending"]
    current_task = pending[0]["title"] if pending else "final showcase"

    prompt = (
        f"Give a 1-sentence motivational nudge for a student on week {week}/15 of their "
        f"AI Counter-Drone System project, currently working on: {current_task}. "
        "Be specific and technical. No fluff."
    )

    try:
        response = _get_client().chat.completions.create(
            model="google/gemini-2.0-flash-lite",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return f"Week {week}: Stay focused on {current_task} — every line of code gets you closer to AEGIS."


def generate_pitch(db) -> str:
    metrics = db.get_all_metrics()
    logs = db.get_all_logs()
    all_tasks = db.get_all_tasks()
    completed = [t for t in all_tasks if t["status"] == "done"]

    metrics_text = "\n".join(
        f"- {m['name']}: {m['current_value']} {m['unit']} (target: {m['target']})"
        for m in metrics
    )
    logs_text = "\n".join(
        f"[{r['date']}] {r['today']}" for r in logs
    ) or "No daily logs recorded."
    tasks_text = "\n".join(f"- {t['title']}" for t in completed) or "No tasks completed yet."

    prompt = f"""You are writing a TKS Focus showcase pitch for a student who built AEGIS — an AI Counter-Drone System.

COMPLETED MILESTONES:
{tasks_text}

PERFORMANCE METRICS:
{metrics_text}

DAILY PROGRESS LOGS:
{logs_text}

Write a compelling 3-paragraph showcase pitch (150-200 words total):
1. The problem AEGIS solves and why it matters now
2. What was built technically (be specific with the actual metrics above)
3. What was learned through the TKS Focus journey

Tone: confident, technical, forward-looking. Written in first person."""

    try:
        response = _get_client().chat.completions.create(
            model="google/gemma-4-31b-it:free",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[Pitch generation failed — API error: {e}]"


STANDUP_PROMPT = """Good morning! Let's do a quick standup. Answer these 3 questions:

1. **Yesterday** — What did you work on? What got done?
2. **Today** — What are you planning to tackle?
3. **Blockers** — Any technical issues, confusion, or things slowing you down?

Keep it crisp. I'll give you focused advice after."""
