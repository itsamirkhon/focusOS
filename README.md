# 🎯 FOCUS OS

> AI-powered progress tracker and mentor for TKS Focus Projects

FOCUS OS is a personal operating system built for TKS (The Knowledge Society) students. It combines a structured task tracker with an AI mentor that knows your project in full detail — keeping you accountable, unblocked, and Showcase-ready.

Built for the **AEGIS** Focus Project: an AI Counter-Drone System (C-UAS).

---

## ✨ Features

- **🤖 ARIA — AI Mentor** — context-aware chat assistant powered by OpenRouter. Knows your roadmap, current week, pending tasks, and metrics. Gives technical, specific, actionable advice — not generic motivation.
- **📊 Live Dashboard** — week progress, phase completion, streak counter, daily nudge, and all key metrics vs targets at a glance.
- **✅ Task Engine** — 21 tasks across 5 phases (Foundation → Learn → Replicate × 2 → Create → Showcase), each with full details, resources, and expected output. Click any task to expand.
- **📈 Metrics Tracker** — track mAP, classification accuracy, inference speed, article views, and LSTM ADE against targets. Color-coded progress.
- **📓 Daily Standup** — one-click morning standup: what did you do, what's the plan, any blockers.
- **🎤 Showcase Pitch Generator** — auto-generates your pitch from all logged data when you hit Week 14.

---

## 🗂️ Project Structure

```
focus-os/
├── app.py                  # Streamlit UI — main entry point
├── mentor.py               # OpenRouter AI logic + context injection
├── database.py             # SQLite operations (tasks, logs, metrics, chat)
├── roadmap.py              # Full AEGIS roadmap seed data (21 tasks, 5 metrics)
├── prompts.py              # All system prompts and templates
├── .env                    # API key (not committed)
├── .env.example            # Template for .env
├── focus_os.db             # SQLite database (auto-created on first run)
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/itsamirkhon/focusOS.git
cd focusOS
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your OpenRouter API key

```bash
cp .env.example .env
```

Open `.env` and add your key:

```
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxxxxxx
```

Get a free API key at [openrouter.ai/keys](https://openrouter.ai/keys).

### 5. Run the app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

> **First run:** the database is automatically created and seeded with all 21 tasks and 5 metrics. No manual setup needed.

---

## 🧠 AI Mentor — How It Works

ARIA (Autonomous Research & Innovation Advisor) uses **dynamic context injection** instead of RAG. On every message, the system:

1. Pulls your live project state from SQLite (tasks, metrics, recent logs)
2. Builds a structured context string (~6KB)
3. Injects it directly into the system prompt
4. Appends the last 10 chat messages as conversation memory
5. Sends everything to OpenRouter

This means ARIA always has up-to-date knowledge of your project — without a vector database.

```
User message
     +
Live DB context (week, phase, pending tasks, metrics, logs)
     +
Last 10 chat messages
     ↓
OpenRouter → anthropic/claude-sonnet-4-5
     ↓
ARIA response
```

---

## 🤖 Models Used

| Feature | Model | Why |
|---|---|---|
| AI Mentor (chat) | `anthropic/claude-sonnet-4-5` | Best long-context technical reasoning |
| Daily nudge | `google/gemini-2.0-flash` | Fast and cheap for short prompts |
| Showcase pitch | `anthropic/claude-opus-4` | Maximum quality for final output |

All models accessed via [OpenRouter](https://openrouter.ai) — one API key, unified billing.

---

## 📋 The 5 Phases

| Phase | Weeks | Goal | Key Output |
|---|---|---|---|
| **Phase 0** — Foundation | 1–2 | Dev environment + scope | scope.md, literature review |
| **Phase 1** — Learn | 3–4 | Publish research article | Medium/Substack article (200+ views) |
| **Phase 2** — Replicate 1 | 5–7 | YOLOv8 + ByteTrack detector | mAP > 75%, tracker demo video |
| **Phase 3** — Replicate 2 | 8–9 | Threat classifier | Accuracy > 85%, confusion matrix |
| **Phase 4** — Create | 10–13 | AEGIS full pipeline | LSTM predictor + dashboard |
| **Phase 5** — Showcase | 14–15 | Pitch + demo | Demo video + published article |

---

## 📊 Success Metrics

| Metric | Target |
|---|---|
| YOLOv8 mAP@0.5 | > 75% |
| Threat Classification Accuracy | > 85% |
| Inference Speed | < 50 ms/frame |
| LSTM Trajectory ADE | < 1.5 m |
| Article Views | > 200 |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| AI | OpenRouter API (OpenAI-compatible SDK) |
| Database | SQLite (via sqlite3 — no setup needed) |
| Language | Python 3.11+ |
| Environment | python-dotenv |

---

## 📦 Requirements

```
streamlit>=1.32.0
openai>=1.14.0
python-dotenv>=1.0.0
```

Install with:
```bash
pip install -r requirements.txt
```

---

## 🔒 Environment Variables

| Variable | Description | Required |
|---|---|---|
| `OPENROUTER_API_KEY` | Your OpenRouter API key | ✅ Yes |

Never commit your `.env` file. It is already listed in `.gitignore`.

---

## 🗺️ Roadmap / What's Next

- [ ] Multi-project support (track multiple TKS Focus projects)
- [ ] File upload: attach paper PDFs → ARIA can reference them
- [ ] Weekly digest email (auto-generated summary every Sunday)
- [ ] ChromaDB RAG layer for large knowledge base (papers, notes)
- [ ] Mobile-friendly layout
- [ ] Export Showcase pitch as PDF / slide deck

---

## 🙋 About This Project

FOCUS OS was built as a companion tool for a TKS Focus Project on **AEGIS** — an AI-powered Counter-Unmanned Aerial System (C-UAS) for real-time hostile drone detection, classification, and trajectory prediction.

The idea: if you're building something ambitious, you need a system that holds you accountable and helps you think — not just a to-do list.

---

## 📄 License

This project is licensed under the **GNU General Public License v2.0 (GPL-2.0)**.

You are free to use, modify, and distribute this software, but any derivative work must also be released under GPL-2.0. See the [LICENSE](LICENSE) file for full terms.

---

*Built with [Streamlit](https://streamlit.io) · Powered by [OpenRouter](https://openrouter.ai)*
