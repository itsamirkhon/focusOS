import streamlit as st
import database as db
import mentor

st.set_page_config(page_title="FOCUS OS", layout="wide", page_icon="🎯")

# ── Init DB and session state ──────────────────────────────────────────────────
db.init_db()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [dict(r) for r in db.get_chat_history(limit=50)]
if "nudge" not in st.session_state:
    st.session_state.nudge = mentor.generate_nudge(db)
if "pitch" not in st.session_state:
    st.session_state.pitch = None
if "generating_pitch" not in st.session_state:
    st.session_state.generating_pitch = False

PHASE_LABELS = {
    0: "Phase 0 — Foundation",
    1: "Phase 1 — Learn",
    2: "Phase 2 — Replicate 1",
    3: "Phase 3 — Replicate 2",
    4: "Phase 4 — Create",
    5: "Phase 5 — Showcase",
}

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("## 🎯 FOCUS OS — AEGIS Project Tracker")
st.divider()

tab1, tab2, tab3 = st.tabs(["🏠 Dashboard", "✅ Tasks", "🤖 AI Mentor"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    all_tasks = db.get_all_tasks()
    completed_tasks = [t for t in all_tasks if t["status"] == "done"]
    current_week = db.get_current_week()
    current_phase = db.get_current_phase()
    streak = db.get_active_streak()

    # ── Metric cards ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📅 Current Week", f"{current_week} / 15")
    c2.metric("🔬 Current Phase", PHASE_LABELS.get(current_phase, str(current_phase)))
    c3.metric("✅ Tasks Completed", f"{len(completed_tasks)} / {len(all_tasks)}")
    c4.metric("🔥 Active Streak", f"{streak} day{'s' if streak != 1 else ''}")

    st.divider()

    # ── Progress bars ─────────────────────────────────────────────────────────
    col_left, col_right = st.columns(2)

    with col_left:
        overall_pct = len(completed_tasks) / len(all_tasks) if all_tasks else 0
        st.markdown("**Overall Project Progress**")
        st.progress(overall_pct, text=f"{int(overall_pct * 100)}%")

    with col_right:
        phase_tasks = [t for t in all_tasks if t["phase"] == current_phase]
        phase_done = [t for t in phase_tasks if t["status"] == "done"]
        phase_pct = len(phase_done) / len(phase_tasks) if phase_tasks else 0
        st.markdown(f"**{PHASE_LABELS.get(current_phase, 'Phase')} Progress**")
        st.progress(phase_pct, text=f"{int(phase_pct * 100)}%")

    st.divider()

    # ── Mentor nudge ──────────────────────────────────────────────────────────
    st.markdown("**💡 Today's Mentor Nudge**")
    st.info(st.session_state.nudge)
    if st.button("🔄 Refresh Nudge"):
        st.session_state.nudge = mentor.generate_nudge(db)
        st.rerun()

    st.divider()

    # ── Metrics table ─────────────────────────────────────────────────────────
    st.markdown("**📊 Performance Metrics**")
    metrics = db.get_all_metrics()

    header_cols = st.columns([3, 2, 2, 2, 1])
    header_cols[0].markdown("**Metric**")
    header_cols[1].markdown("**Current**")
    header_cols[2].markdown("**Target**")
    header_cols[3].markdown("**Unit**")
    header_cols[4].markdown("**Status**")

    for m in metrics:
        row_cols = st.columns([3, 2, 2, 2, 1])
        row_cols[0].write(m["name"])
        row_cols[1].write(m["current_value"])
        row_cols[2].write(m["target"])
        row_cols[3].write(m["unit"])

        if m["current_value"] >= m["target"]:
            row_cols[4].markdown("🟢")
        elif m["current_value"] > m["target"] * 0.5:
            row_cols[4].markdown("🟡")
        else:
            row_cols[4].markdown("🔴")

    # ── Daily Log form ────────────────────────────────────────────────────────
    st.divider()
    st.markdown("**📝 Daily Log**")
    with st.form("daily_log_form"):
        yesterday_input = st.text_area("Yesterday — What did you accomplish?", height=80)
        today_input = st.text_area("Today — What will you work on?", height=80)
        blockers_input = st.text_area("Blockers — Any issues? (leave blank if none)", height=60)
        submitted = st.form_submit_button("Save Log")
        if submitted:
            if today_input.strip():
                db.add_log(yesterday_input, today_input, blockers_input)
                st.success("Log saved!")
                st.rerun()
            else:
                st.warning("Please fill in at least the 'Today' field.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: TASKS
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### Task Board")

    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        phase_filter = st.selectbox(
            "Filter by Phase",
            options=["All"] + list(range(6)),
            format_func=lambda x: "All Phases" if x == "All" else PHASE_LABELS.get(x, str(x)),
        )
    with filter_col2:
        status_filter = st.selectbox(
            "Filter by Status",
            options=["All", "pending", "done"],
            format_func=lambda x: {"All": "All Statuses", "pending": "Pending", "done": "Completed"}.get(x, x),
        )

    phase_arg = None if phase_filter == "All" else phase_filter
    status_arg = None if status_filter == "All" else status_filter
    tasks = db.get_tasks(phase=phase_arg, status=status_arg)

    # Group by phase
    from collections import defaultdict
    phase_groups = defaultdict(list)
    for t in tasks:
        phase_groups[t["phase"]].append(t)

    if not tasks:
        st.info("No tasks match the current filter.")
    else:
        for phase_num in sorted(phase_groups.keys()):
            phase_tasks = phase_groups[phase_num]
            done_count = sum(1 for t in phase_tasks if t["status"] == "done")
            label = f"{PHASE_LABELS.get(phase_num, f'Phase {phase_num}')} — {done_count}/{len(phase_tasks)} done"

            with st.expander(label, expanded=(phase_num == db.get_current_phase())):
                for task in phase_tasks:
                    col_check, col_info = st.columns([1, 11])
                    is_done = task["status"] == "done"
                    checked = col_check.checkbox(
                        f"task_{task['id']}",
                        value=is_done,
                        key=f"task_{task['id']}",
                        label_visibility="collapsed",
                    )
                    if checked != is_done:
                        if checked:
                            db.complete_task(task["id"])
                        else:
                            db.uncomplete_task(task["id"])
                        st.rerun()

                    with col_info:
                        title_text = f"~~{task['title']}~~" if is_done else f"**{task['title']}**"
                        st.markdown(title_text)
                        st.caption(f"Week {task['week']} · {task['description']}")

                        # Detail modal (nested expander)
                        with st.expander("View details", expanded=False):
                            if task.get("details"):
                                st.markdown(task["details"])
                            if task.get("resources"):
                                st.markdown("**📎 Resources**")
                                for link in task["resources"].split("|"):
                                    link = link.strip()
                                    if link.startswith("http"):
                                        st.markdown(f"- [{link}]({link})")
                                    else:
                                        st.markdown(f"- {link}")
                            if task.get("expected_output"):
                                st.success(f"**✅ Expected output:** {task['expected_output']}")
                    st.divider()

    st.divider()

    # ── Update Metric section ─────────────────────────────────────────────────
    st.markdown("### Update Metric")
    all_metrics = db.get_all_metrics()
    if all_metrics:
        metric_col1, metric_col2, metric_col3 = st.columns([3, 2, 1])
        with metric_col1:
            selected_metric = st.selectbox(
                "Metric",
                options=all_metrics,
                format_func=lambda m: f"{m['name']} (current: {m['current_value']} {m['unit']})",
            )
        with metric_col2:
            new_val = st.number_input(
                "New Value",
                min_value=0.0,
                value=float(selected_metric["current_value"]),
                step=0.1,
            )
        with metric_col3:
            st.markdown("&nbsp;", unsafe_allow_html=True)
            if st.button("Update"):
                db.update_metric(selected_metric["id"], new_val)
                st.success(f"Updated {selected_metric['name']} → {new_val} {selected_metric['unit']}")
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: AI MENTOR
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 🤖 ARIA — Your AI Mentor")

    # ── Action buttons ────────────────────────────────────────────────────────
    btn_col1, btn_col2, btn_col3 = st.columns([2, 2, 4])

    with btn_col1:
        if st.button("📋 Daily Standup"):
            db.save_message("assistant", mentor.STANDUP_PROMPT)
            st.session_state.chat_history.append(
                {"role": "assistant", "content": mentor.STANDUP_PROMPT}
            )
            st.rerun()

    with btn_col2:
        current_week_val = db.get_current_week()
        if current_week_val >= 14:
            if st.button("🚀 Generate Showcase Pitch"):
                st.session_state.generating_pitch = True

    # ── Pitch display ─────────────────────────────────────────────────────────
    if st.session_state.generating_pitch:
        with st.spinner("ARIA is crafting your showcase pitch..."):
            pitch_text = mentor.generate_pitch(db)
            st.session_state.pitch = pitch_text
            st.session_state.generating_pitch = False

    if st.session_state.pitch:
        with st.expander("🚀 Your Showcase Pitch", expanded=True):
            st.markdown(st.session_state.pitch)
            if st.button("Regenerate Pitch"):
                st.session_state.generating_pitch = True
                st.session_state.pitch = None
                st.rerun()

    st.divider()

    # ── Chat history ──────────────────────────────────────────────────────────
    chat_container = st.container()
    with chat_container:
        if not st.session_state.chat_history:
            st.markdown(
                "_No messages yet. Say hello to ARIA or click **Daily Standup** to get started._"
            )
        else:
            for msg in st.session_state.chat_history:
                with st.chat_message(msg["role"] if msg["role"] == "user" else "assistant"):
                    st.markdown(msg["content"])

    # ── Chat input ────────────────────────────────────────────────────────────
    user_input = st.chat_input("Message ARIA...")
    if user_input:
        # Save and display user message immediately
        db.save_message("user", user_input)
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        with st.spinner("ARIA is thinking..."):
            response = mentor.chat_with_mentor(
                user_input, st.session_state.chat_history, db
            )

        db.save_message("assistant", response)
        st.session_state.chat_history.append({"role": "assistant", "content": response})
        st.rerun()
