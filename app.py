import sqlite3
from datetime import datetime
from io import BytesIO

import pandas as pd
import streamlit as st


# =========================================================
# Conflict Quest: From Literary Conflict to Chinese Storytelling
# Python + Streamlit classroom game
# =========================================================

DB_PATH = "conflict_quest.db"


# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="Conflict Quest",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -----------------------------
# CSS styling
# -----------------------------
st.markdown(
    """
    <style>
    .main {
        background: linear-gradient(180deg, #f7f9ff 0%, #ffffff 45%, #f8fbff 100%);
    }
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    .quest-title {
        padding: 1.4rem;
        border-radius: 22px;
        background: linear-gradient(135deg, #202A44, #5B4B8A);
        color: white;
        box-shadow: 0 8px 22px rgba(32, 42, 68, 0.22);
        margin-bottom: 1rem;
    }
    .quest-title h1 {
        margin-bottom: 0.2rem;
        font-size: 2.4rem;
    }
    .quest-title h3 {
        margin-top: 0.2rem;
        font-weight: 400;
        color: #F5E9FF;
    }
    .quest-card {
        padding: 1.1rem 1.2rem;
        border-radius: 18px;
        background: #ffffff;
        border: 1px solid #e8e8f5;
        box-shadow: 0 6px 20px rgba(41, 55, 90, 0.08);
        margin-bottom: 1rem;
    }
    .mini-card {
        padding: 0.9rem;
        border-radius: 15px;
        background: #fbfcff;
        border: 1px solid #e4e8f6;
        margin-bottom: 0.75rem;
    }
    .mission-box {
        padding: 1rem;
        border-radius: 18px;
        background: #fff8e6;
        border-left: 7px solid #f4b400;
        margin-bottom: 1rem;
    }
    .theory-box {
        padding: 0.9rem 1rem;
        border-radius: 16px;
        background: #eef6ff;
        border-left: 6px solid #2b78e4;
        margin-bottom: 0.8rem;
    }
    .badge {
        display: inline-block;
        padding: 0.25rem 0.55rem;
        border-radius: 999px;
        background: #efe8ff;
        color: #4c3575;
        font-weight: 700;
        font-size: 0.85rem;
        margin-right: 0.35rem;
    }
    .small-muted {
        color: #667085;
        font-size: 0.92rem;
    }
    .footer-note {
        color: #697386;
        font-size: 0.9rem;
        border-top: 1px solid #e8e8f5;
        padding-top: 0.8rem;
        margin-top: 1.2rem;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e8e8f5;
        padding: 0.75rem;
        border-radius: 16px;
        box-shadow: 0 4px 14px rgba(41, 55, 90, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# Database functions
# -----------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_name TEXT UNIQUE,
            team_members TEXT,
            class_name TEXT,
            level1_score INTEGER DEFAULT 0,
            level2_score INTEGER DEFAULT 0,
            level3_score INTEGER DEFAULT 0,
            level4_score INTEGER DEFAULT 0,
            total_score INTEGER DEFAULT 0,
            cultural_element TEXT,
            main_character TEXT,
            desire TEXT,
            obstacle TEXT,
            conflict_type TEXT,
            cultural_meaning TEXT,
            audience TEXT,
            misunderstanding TEXT,
            message TEXT,
            ai_feedback TEXT,
            ai_decision TEXT,
            ai_reflection TEXT,
            final_title TEXT,
            final_framework TEXT,
            final_pitch TEXT,
            final_ai_use_reflection TEXT,
            submission_time TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def upsert_record(data: dict):
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    c = conn.cursor()

    group_name = data.get("group_name", "").strip()
    if not group_name:
        conn.close()
        return

    existing = c.execute(
        "SELECT id FROM submissions WHERE group_name = ?", (group_name,)
    ).fetchone()

    data["total_score"] = int(data.get("level1_score", 0) or 0) + int(data.get("level2_score", 0) or 0) + int(data.get("level3_score", 0) or 0) + int(data.get("level4_score", 0) or 0)
    data["submission_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    columns = [
        "group_name", "team_members", "class_name",
        "level1_score", "level2_score", "level3_score", "level4_score", "total_score",
        "cultural_element", "main_character", "desire", "obstacle", "conflict_type",
        "cultural_meaning", "audience", "misunderstanding", "message",
        "ai_feedback", "ai_decision", "ai_reflection",
        "final_title", "final_framework", "final_pitch", "final_ai_use_reflection",
        "submission_time"
    ]

    if existing:
        set_clause = ", ".join([f"{col}=?" for col in columns if col != "group_name"])
        values = [data.get(col, "") for col in columns if col != "group_name"] + [group_name]
        c.execute(f"UPDATE submissions SET {set_clause} WHERE group_name=?", values)
    else:
        placeholders = ", ".join(["?"] * len(columns))
        values = [data.get(col, "") for col in columns]
        c.execute(f"INSERT INTO submissions ({', '.join(columns)}) VALUES ({placeholders})", values)

    conn.commit()
    conn.close()


def get_all_records():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    df = pd.read_sql_query("SELECT * FROM submissions", conn)
    conn.close()
    if not df.empty:
        df = df.sort_values(by=["total_score", "submission_time"], ascending=[False, True])
    return df


def get_record_by_group(group_name: str):
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    df = pd.read_sql_query(
        "SELECT * FROM submissions WHERE group_name = ?",
        conn,
        params=(group_name,),
    )
    conn.close()
    return df.iloc[0].to_dict() if not df.empty else None


# -----------------------------
# Session state
# -----------------------------
def init_session():
    defaults = {
        "group_name": "",
        "team_members": "",
        "class_name": "",
        "level1_score": 0,
        "level2_score": 0,
        "level3_score": 0,
        "level4_score": 0,
        "cultural_element": "",
        "main_character": "",
        "desire": "",
        "obstacle": "",
        "conflict_type": "",
        "cultural_meaning": "",
        "audience": "",
        "misunderstanding": "",
        "message": "",
        "ai_feedback": "",
        "ai_decision": "",
        "ai_reflection": "",
        "final_title": "",
        "final_framework": "",
        "final_pitch": "",
        "final_ai_use_reflection": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def collect_session_data():
    return {
        "group_name": st.session_state.group_name,
        "team_members": st.session_state.team_members,
        "class_name": st.session_state.class_name,
        "level1_score": st.session_state.level1_score,
        "level2_score": st.session_state.level2_score,
        "level3_score": st.session_state.level3_score,
        "level4_score": st.session_state.level4_score,
        "cultural_element": st.session_state.cultural_element,
        "main_character": st.session_state.main_character,
        "desire": st.session_state.desire,
        "obstacle": st.session_state.obstacle,
        "conflict_type": st.session_state.conflict_type,
        "cultural_meaning": st.session_state.cultural_meaning,
        "audience": st.session_state.audience,
        "misunderstanding": st.session_state.misunderstanding,
        "message": st.session_state.message,
        "ai_feedback": st.session_state.ai_feedback,
        "ai_decision": st.session_state.ai_decision,
        "ai_reflection": st.session_state.ai_reflection,
        "final_title": st.session_state.final_title,
        "final_framework": st.session_state.final_framework,
        "final_pitch": st.session_state.final_pitch,
        "final_ai_use_reflection": st.session_state.final_ai_use_reflection,
    }


def save_progress():
    if st.session_state.group_name.strip():
        upsert_record(collect_session_data())


def total_score():
    return (
        st.session_state.level1_score
        + st.session_state.level2_score
        + st.session_state.level3_score
        + st.session_state.level4_score
    )


def show_header():
    st.markdown(
        """
        <div class="quest-title">
            <h1>🎮 Conflict Quest</h1>
            <h3>From Literary Conflict to Chinese Storytelling</h3>
            <p><b>冲突闯关：从文学冲突到中国故事表达</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_progress():
    progress = total_score() / 100
    st.progress(progress)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🏁 Level 1", f"{st.session_state.level1_score}/25")
    c2.metric("🕵️ Level 2", f"{st.session_state.level2_score}/25")
    c3.metric("✍️ Level 3", f"{st.session_state.level3_score}/25")
    c4.metric("🤖 Level 4", f"{st.session_state.level4_score}/25")
    c5.metric("🏆 Total", f"{total_score()}/100")


# -----------------------------
# Data for levels
# -----------------------------
story_map_questions = [
    {
        "event": "Geraldine teaches Junior to despise darker-skinned children.",
        "answer": "Exposition",
        "correct": "Correct! This event introduces the social background and character relationship.",
        "wrong": "Try again. This event belongs to the exposition because it introduces the social background and character relationship.",
    },
    {
        "event": "Junior lures Pecola into his house by saying he has kittens.",
        "answer": "Rising Action",
        "correct": "Correct! This event increases tension and pushes the story toward direct conflict.",
        "wrong": "Try again. This event is part of the rising action because it moves the plot toward confrontation.",
    },
    {
        "event": "Junior throws the cat at Pecola and enjoys her fear.",
        "answer": "Conflict",
        "correct": "Correct! This moment shows direct interpersonal conflict between Junior and Pecola.",
        "wrong": "Try again. This moment creates direct conflict because Junior deliberately hurts and frightens Pecola.",
    },
    {
        "event": "Geraldine returns, sees the dead cat, ignores Junior’s fault, and blames Pecola.",
        "answer": "Climax",
        "correct": "Correct! This event is the emotional peak of the story because the conflict reaches its most painful moment.",
        "wrong": "Try again. This event is closer to the climax because the conflict reaches its emotional peak.",
    },
    {
        "event": "Pecola backs out of the house in humiliation and coldness.",
        "answer": "Falling Action",
        "correct": "Correct! This event shows the emotional consequence after the climax.",
        "wrong": "Try again. This is falling action because it shows what happens after the most intense conflict.",
    },
    {
        "event": "No one protects Pecola, and the harm caused by racism remains unresolved.",
        "answer": "Resolution",
        "correct": "Correct! This unresolved ending reveals the lasting harm of internalized racism.",
        "wrong": "Try again. This is the resolution because it shows the final meaning and unresolved consequence of the conflict.",
    },
]

narrative_options = [
    "Exposition",
    "Conflict",
    "Rising Action",
    "Climax",
    "Falling Action",
    "Resolution",
]

conflict_questions = [
    {
        "prompt": "“You nasty little black bitch. Get out of my house.”",
        "options": [
            "A. Person vs. Person",
            "B. Person vs. Society",
            "C. Person vs. Self",
            "D. Both Person vs. Person and Person vs. Society",
        ],
        "answer": "D. Both Person vs. Person and Person vs. Society",
        "feedback": "Excellent. This sentence shows direct interpersonal conflict, but it also reflects social prejudice and internalized racism.",
    },
    {
        "prompt": "Pecola believes that having blue eyes may make her lovable.",
        "options": [
            "A. Person vs. Person",
            "B. Person vs. Society",
            "C. Person vs. Self",
            "D. Person vs. Nature",
        ],
        "answer": "C. Person vs. Self",
        "feedback": "Excellent. Pecola’s desire for blue eyes reveals an inner conflict shaped by social beauty standards.",
    },
    {
        "prompt": "White beauty standards shape how Black girls see themselves.",
        "options": [
            "A. Person vs. Society",
            "B. Person vs. Nature",
            "C. Person vs. Technology",
            "D. Person vs. Supernatural Forces",
        ],
        "answer": "A. Person vs. Society",
        "feedback": "Excellent. This conflict is social because oppressive beauty standards influence identity and self-worth.",
    },
    {
        "prompt": "Junior torments Pecola and falsely accuses her of killing the cat.",
        "options": [
            "A. Person vs. Person",
            "B. Person vs. Nature",
            "C. Person vs. Technology",
            "D. Person vs. Supernatural Forces",
        ],
        "answer": "A. Person vs. Person",
        "feedback": "Correct. Junior directly attacks Pecola, creating interpersonal conflict.",
    },
    {
        "prompt": "Geraldine distinguishes between “colored people” and “niggers” and teaches Junior to despise darker-skinned children.",
        "options": [
            "A. Person vs. Nature",
            "B. Person vs. Society",
            "C. Person vs. Technology",
            "D. Person vs. Supernatural Forces",
        ],
        "answer": "B. Person vs. Society",
        "feedback": "Correct. Geraldine’s attitude reflects social hierarchy, internalized racism, and imposed identity values.",
    },
]

cultural_elements = [
    "Peking Opera",
    "Sichuan Opera Face-changing",
    "Chinese Calligraphy",
    "Acupuncture",
    "Erhu",
    "Sugar Painting",
    "Spring Festival Customs",
    "Intangible Cultural Heritage",
    "Chinese Tea Culture",
    "Traditional Chinese Clothing",
    "Other",
]

conflict_types = [
    "Person vs. Person",
    "Person vs. Society",
    "Person vs. Self",
    "Person vs. Nature",
    "Person vs. Technology",
]


# -----------------------------
# AI-style rule-based coach
# -----------------------------
def generate_ai_feedback():
    feedback_items = []

    obstacle = st.session_state.obstacle.strip()
    desire = st.session_state.desire.strip()
    cultural_meaning = st.session_state.cultural_meaning.strip()
    element = st.session_state.cultural_element

    if len(obstacle) < 30:
        feedback_items.append(
            "1. Conflict clarity: Your story idea is meaningful, but the obstacle is still weak. Consider adding a social misunderstanding, family pressure, peer judgment, or an internal fear."
        )
    else:
        feedback_items.append(
            "1. Conflict clarity: Your conflict is becoming clear because the character faces a concrete barrier, pressure, or misunderstanding."
        )

    if len(desire) < 30:
        feedback_items.append(
            "2. Character desire: The character’s desire needs to be stronger. A good story usually begins with a character who wants something deeply."
        )
    else:
        feedback_items.append(
            "2. Character desire: The character’s desire is specific enough to drive the story forward."
        )

    if len(cultural_meaning) < 30:
        feedback_items.append(
            "3. Cultural communication: The Chinese cultural element needs clearer explanation for international readers. Try to show what value, identity, or emotion it carries."
        )
    else:
        feedback_items.append(
            "3. Cultural communication: The cultural meaning is visible. You can strengthen it by showing the value through action, dialogue, or a turning point."
        )

    element_feedback = {
        "Sichuan Opera Face-changing": "4. Cultural coaching: Consider showing that face-changing is not only a performance trick, but also a cultural art form connected with emotion, identity, and heritage.",
        "Chinese Calligraphy": "4. Cultural coaching: Consider showing that calligraphy is not only writing, but also patience, discipline, aesthetics, and cultural memory.",
        "Peking Opera": "4. Cultural coaching: Consider showing that Peking Opera is not only old-fashioned performance, but also a living form of storytelling, voice, gesture, and cultural identity.",
        "Acupuncture": "4. Cultural coaching: Consider showing how acupuncture may be misunderstood as mysterious, while it reflects a traditional understanding of body, balance, and healing.",
        "Erhu": "4. Cultural coaching: Consider showing how the sound of Erhu carries emotion, memory, and cultural atmosphere.",
        "Sugar Painting": "4. Cultural coaching: Consider showing the tension between traditional craftsmanship and modern commercial culture.",
    }

    if element in element_feedback:
        feedback_items.append(element_feedback[element])
    else:
        feedback_items.append(
            "4. Cultural coaching: Try to make the cultural element meaningful in the plot, not only decorative in the setting."
        )

    return "\n\n".join(feedback_items)


# -----------------------------
# Pages
# -----------------------------
def page_home():
    st.markdown(
        """
        <div class="mission-box">
        <h3>🌍 Final Mission</h3>
        <p><b>You are Global Story Designers.</b> Your task is to learn how conflict works in <i>The Bluest Eye</i> and design a short English story framework that tells a Chinese cultural story to the world.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="quest-card">', unsafe_allow_html=True)
    st.subheader("🧑‍🤝‍🧑 Team Login / 小组信息")
    col1, col2 = st.columns(2)
    with col1:
        group_name = st.text_input("Group Name / 小组名称 *", value=st.session_state.group_name)
        team_members = st.text_input("Team Members / 小组成员（optional）", value=st.session_state.team_members)
    with col2:
        class_name = st.text_input("Class / 班级（optional）", value=st.session_state.class_name)
        load_old = st.checkbox("Load existing group record if this group has submitted before / 读取已有记录")

    if st.button("🚀 Start / Save Team Info", type="primary"):
        if not group_name.strip():
            st.warning("Please enter your group name first.")
        else:
            st.session_state.group_name = group_name.strip()
            st.session_state.team_members = team_members.strip()
            st.session_state.class_name = class_name.strip()

            if load_old:
                old = get_record_by_group(st.session_state.group_name)
                if old:
                    for key in old:
                        if key in st.session_state:
                            st.session_state[key] = old[key] if old[key] is not None else ""
                    st.success("Existing record loaded. You can continue revising.")
                else:
                    st.info("No existing record found. A new record will be created.")
            save_progress()
            st.success(f"Welcome, {st.session_state.group_name}! Your quest has started.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="quest-card">', unsafe_allow_html=True)
    st.subheader("🎯 Learning Design")
    st.markdown(
        """
        <span class="badge">Self-efficacy</span>
        <span class="badge">Learner engagement</span>
        <span class="badge">Game-based learning</span>
        <span class="badge">AI-assisted learning</span>
        <span class="badge">Production-oriented learning</span>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="theory-box"><b>Problem 1:</b> Students may lack confidence in English expression. The game begins with low-threshold tasks, instant feedback, and success experience.</div>
        <div class="theory-box"><b>Problem 2:</b> Classroom participation may remain superficial. The game uses missions, scores, feedback, group cooperation, and leaderboard to deepen engagement.</div>
        <div class="theory-box"><b>Problem 3:</b> Students may struggle to transfer text analysis to intercultural expression. The final mission moves from literary conflict to Chinese storytelling.</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


def page_level1():
    st.subheader("🏁 Level 1: Story Map Race")
    st.info("Mission: Match each plot event from The Bluest Eye to the correct narrative structure position.")
    st.caption("Teaching purpose: Build narrative-structure awareness and create early success experiences.")

    with st.form("level1_form"):
        answers = []
        for i, q in enumerate(story_map_questions, start=1):
            st.markdown(f'<div class="mini-card"><b>Question {i}</b><br>{q["event"]}</div>', unsafe_allow_html=True)
            ans = st.selectbox(
                f"Choose the narrative position for Question {i}",
                ["-- Select --"] + narrative_options,
                key=f"l1_q{i}",
            )
            answers.append(ans)
        submitted = st.form_submit_button("Submit Level 1 🏁", type="primary")

    if submitted:
        correct_count = 0
        for i, (ans, q) in enumerate(zip(answers, story_map_questions), start=1):
            if ans == q["answer"]:
                correct_count += 1
                st.success(f"Q{i}: {q['correct']}")
            else:
                st.warning(f"Q{i}: {q['wrong']} Correct answer: {q['answer']}")
        score = correct_count * 4 + (1 if correct_count == 6 else 0)
        st.session_state.level1_score = score
        save_progress()
        st.metric("Your Level 1 Score", f"{score}/25")
        if score == 25:
            st.balloons()
            st.success("Badge earned: 🏁 Narrative Mapper!")


def page_level2():
    st.subheader("🕵️ Level 2: Conflict Detective")
    st.info("Mission: Identify conflict types and explain how conflict reveals deeper social and identity issues.")
    st.caption("Teaching purpose: Move from plot-level understanding to thematic analysis.")

    with st.form("level2_form"):
        answers = []
        for i, q in enumerate(conflict_questions, start=1):
            st.markdown(f'<div class="mini-card"><b>Question {i}</b><br>{q["prompt"]}</div>', unsafe_allow_html=True)
            ans = st.radio(
                f"Choose the conflict type for Question {i}",
                q["options"],
                key=f"l2_q{i}",
                index=None,
            )
            answers.append(ans)
        submitted = st.form_submit_button("Submit Level 2 🕵️", type="primary")

    if submitted:
        correct_count = 0
        for i, (ans, q) in enumerate(zip(answers, conflict_questions), start=1):
            if ans == q["answer"]:
                correct_count += 1
                st.success(f"Q{i}: {q['feedback']}")
            else:
                st.warning(f"Q{i}: Try again. Correct answer: {q['answer']}")
        score = correct_count * 5
        st.session_state.level2_score = score
        save_progress()
        st.metric("Your Level 2 Score", f"{score}/25")
        if score == 25:
            st.success("Badge earned: 🕵️ Conflict Detective!")


def page_level3():
    st.subheader("✍️ Level 3: Conflict Builder")
    st.info("Mission: Choose a Chinese cultural element and design a story conflict for international readers.")
    st.caption("Teaching purpose: Transfer literary conflict analysis into Chinese cultural storytelling.")

    with st.form("level3_form"):
        cultural_element = st.selectbox(
            "Choose a Chinese cultural element",
            cultural_elements,
            index=cultural_elements.index(st.session_state.cultural_element) if st.session_state.cultural_element in cultural_elements else 0,
        )
        main_character = st.text_input(
            "1. Who is the main character?",
            value=st.session_state.main_character,
            placeholder="Example: A shy first-year student who learns Sichuan Opera from her grandfather",
        )
        desire = st.text_area(
            "2. What does he/she want?",
            value=st.session_state.desire,
            placeholder="Write the character's strong desire in detail.",
        )
        obstacle = st.text_area(
            "3. What obstacle does he/she face?",
            value=st.session_state.obstacle,
            placeholder="Add a real barrier, pressure, misunderstanding, or internal fear.",
        )
        conflict_type = st.selectbox(
            "4. What type of conflict is it?",
            conflict_types,
            index=conflict_types.index(st.session_state.conflict_type) if st.session_state.conflict_type in conflict_types else 0,
        )
        cultural_meaning = st.text_area(
            "5. What Chinese cultural meaning should be communicated?",
            value=st.session_state.cultural_meaning,
        )
        audience = st.text_input(
            "6. Who is the international audience?",
            value=st.session_state.audience,
            placeholder="Example: international university students interested in Asian culture",
        )
        misunderstanding = st.text_area(
            "7. What misunderstanding may international readers have?",
            value=st.session_state.misunderstanding,
        )
        message = st.text_area(
            "8. What message do you want to deliver?",
            value=st.session_state.message,
        )

        submitted = st.form_submit_button("Submit Level 3 ✍️", type="primary")

    if submitted:
        warnings = []
        if len(main_character.strip()) < 5:
            warnings.append("Please make your main character more specific.")
        if len(desire.strip()) < 20:
            warnings.append("Your character’s desire needs to be stronger and more specific. What does the character really want?")
        if len(obstacle.strip()) < 20:
            warnings.append("The obstacle is still weak. A good conflict needs a real barrier, pressure, or misunderstanding.")
        if len(cultural_meaning.strip()) < 20:
            warnings.append("Please explain the cultural value behind this element, not only its appearance.")
        if not audience.strip() or not misunderstanding.strip() or not message.strip():
            warnings.append("Please complete all fields before moving to the AI Conflict Coach.")

        if warnings:
            st.session_state.level3_score = 0
            for w in warnings:
                st.warning(w)
            save_progress()
        else:
            st.session_state.cultural_element = cultural_element
            st.session_state.main_character = main_character.strip()
            st.session_state.desire = desire.strip()
            st.session_state.obstacle = obstacle.strip()
            st.session_state.conflict_type = conflict_type
            st.session_state.cultural_meaning = cultural_meaning.strip()
            st.session_state.audience = audience.strip()
            st.session_state.misunderstanding = misunderstanding.strip()
            st.session_state.message = message.strip()
            st.session_state.level3_score = 25
            save_progress()
            st.success("Great! You have created a basic conflict framework. Now you are ready to ask the AI Conflict Coach for suggestions.")
            st.metric("Your Level 3 Score", "25/25")


def page_level4():
    st.subheader("🤖 Level 4: AI Conflict Coach")
    st.info("Mission: Use AI-style feedback critically. AI is not the author; it is a coach.")
    st.caption("Teaching purpose: Support AI-assisted learning while protecting student agency and critical revision.")

    if not st.session_state.main_character or not st.session_state.desire or not st.session_state.obstacle:
        st.warning("Please complete Level 3 first. Students must create their own story framework before receiving AI-style feedback.")
        return

    st.markdown('<div class="quest-card">', unsafe_allow_html=True)
    st.write("### Your Story Framework")
    st.write(f"**Cultural element:** {st.session_state.cultural_element}")
    st.write(f"**Main character:** {st.session_state.main_character}")
    st.write(f"**Desire:** {st.session_state.desire}")
    st.write(f"**Obstacle:** {st.session_state.obstacle}")
    st.write(f"**Conflict type:** {st.session_state.conflict_type}")
    st.write(f"**Cultural meaning:** {st.session_state.cultural_meaning}")
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Generate AI-style Coach Feedback 🤖", type="primary"):
        st.session_state.ai_feedback = generate_ai_feedback()
        save_progress()

    if st.session_state.ai_feedback:
        st.markdown('<div class="quest-card">', unsafe_allow_html=True)
        st.write("### 🤖 AI Conflict Coach Feedback")
        st.info(st.session_state.ai_feedback)
        st.markdown("</div>", unsafe_allow_html=True)

        with st.form("level4_form"):
            ai_decision = st.radio(
                "What will your group do with the feedback?",
                ["Accept", "Revise", "Reject"],
                index=["Accept", "Revise", "Reject"].index(st.session_state.ai_decision) if st.session_state.ai_decision in ["Accept", "Revise", "Reject"] else None,
            )
            ai_reflection = st.text_area(
                "Explain your decision. What will you accept, revise, or reject? Why?",
                value=st.session_state.ai_reflection,
            )
            submitted = st.form_submit_button("Submit Level 4 🤖", type="primary")

        if submitted:
            if not ai_decision or len(ai_reflection.strip()) < 20:
                st.warning("Please write a clear reason before submitting. Good writers make decisions, not just accept AI output.")
            else:
                st.session_state.ai_decision = ai_decision
                st.session_state.ai_reflection = ai_reflection.strip()
                st.session_state.level4_score = 25
                save_progress()
                st.success("AI is not the author. It is a coach. Good writers make decisions, revise critically, and keep their own voice.")
                st.metric("Your Level 4 Score", "25/25")


def page_final_submission():
    st.subheader("🏆 Final Submission")
    st.info("Submit your final English micro-story framework and AI-use reflection.")

    if total_score() < 100:
        st.warning("You can still submit, but the full quest score requires completing all four levels.")

    with st.form("final_form"):
        final_title = st.text_input("Title of your micro-story", value=st.session_state.final_title)

        default_framework = f"""1. Main character: {st.session_state.main_character}
2. Desire: {st.session_state.desire}
3. Obstacle: {st.session_state.obstacle}
4. Conflict type: {st.session_state.conflict_type}
5. Cultural element: {st.session_state.cultural_element}
6. Turning point:
7. Cultural message: {st.session_state.message}
8. Target international audience: {st.session_state.audience}
"""
        final_framework = st.text_area(
            "Final story framework",
            value=st.session_state.final_framework or default_framework,
            height=220,
        )
        final_pitch = st.text_area(
            "Final pitch: Please write a 100–150 word English story pitch based on your framework.",
            value=st.session_state.final_pitch,
            height=180,
        )
        final_ai_use_reflection = st.text_area(
            "AI-use reflection: What suggestions did you accept, revise, or reject? How did your group keep your own voice?",
            value=st.session_state.final_ai_use_reflection or st.session_state.ai_reflection,
            height=160,
        )

        submitted = st.form_submit_button("Submit Final Mission 🏆", type="primary")

    if submitted:
        if not st.session_state.group_name.strip():
            st.warning("Please return to Home and enter your group name first.")
        elif not final_title.strip() or len(final_pitch.strip()) < 60 or len(final_ai_use_reflection.strip()) < 40:
            st.warning("Please complete the title, final pitch, and AI-use reflection before final submission.")
        else:
            st.session_state.final_title = final_title.strip()
            st.session_state.final_framework = final_framework.strip()
            st.session_state.final_pitch = final_pitch.strip()
            st.session_state.final_ai_use_reflection = final_ai_use_reflection.strip()
            save_progress()
            st.balloons()
            st.success("Final Mission submitted! Your group has completed the journey from literary conflict to Chinese storytelling.")


def page_leaderboard():
    st.subheader("🏆 Leaderboard")
    st.markdown(
        """
        <div class="mission-box">
        The leaderboard is not only about winning. It shows how each group progresses through challenge, feedback, and revision.
        </div>
        """,
        unsafe_allow_html=True,
    )

    df = get_all_records()
    if df.empty:
        st.info("No submissions yet.")
        return

    leaderboard = df[
        [
            "group_name",
            "level1_score",
            "level2_score",
            "level3_score",
            "level4_score",
            "total_score",
            "cultural_element",
            "submission_time",
        ]
    ].copy()
    leaderboard.insert(0, "Rank", range(1, len(leaderboard) + 1))
    leaderboard = leaderboard.rename(
        columns={
            "group_name": "Group Name",
            "level1_score": "Level 1 Score",
            "level2_score": "Level 2 Score",
            "level3_score": "Level 3 Score",
            "level4_score": "Level 4 Score",
            "total_score": "Total Score",
            "cultural_element": "Cultural Element",
            "submission_time": "Submission Time",
        }
    )
    st.dataframe(leaderboard, use_container_width=True, hide_index=True)


def page_teacher_dashboard():
    st.subheader("📊 Teacher Dashboard")
    st.info("Teacher view: all group scores, story frameworks, AI decisions, and final submissions.")

    # Simple classroom password. Change this before public deployment if needed.
    with st.expander("🔐 Optional Teacher Access"):
        password = st.text_input("Teacher password", type="password", help="Default password is teacher2026. You can change it in app.py.")
        if password and password != "teacher2026":
            st.warning("Incorrect password.")
            return
        elif not password:
            st.caption("For classroom testing, you may leave this open. For public deployment, use the password.")

    df = get_all_records()
    if df.empty:
        st.info("No records yet.")
        return

    display_cols = [
        "group_name", "team_members", "class_name",
        "level1_score", "level2_score", "level3_score", "level4_score", "total_score",
        "cultural_element", "main_character", "desire", "obstacle", "conflict_type",
        "cultural_meaning", "ai_decision", "ai_reflection", "final_pitch", "submission_time"
    ]
    existing_cols = [c for c in display_cols if c in df.columns]
    st.dataframe(df[existing_cols], use_container_width=True, hide_index=True)

    csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Download all records as CSV",
        data=csv_bytes,
        file_name="conflict_quest_records.csv",
        mime="text/csv",
    )

    st.markdown("### 🧾 Detailed Group Records")
    for _, row in df.iterrows():
        with st.expander(f"{row.get('group_name', 'Unknown Group')} | Total: {row.get('total_score', 0)}/100"):
            st.write(f"**Team members:** {row.get('team_members', '')}")
            st.write(f"**Class:** {row.get('class_name', '')}")
            st.write(f"**Cultural element:** {row.get('cultural_element', '')}")
            st.write(f"**Main character:** {row.get('main_character', '')}")
            st.write(f"**Desire:** {row.get('desire', '')}")
            st.write(f"**Obstacle:** {row.get('obstacle', '')}")
            st.write(f"**Conflict type:** {row.get('conflict_type', '')}")
            st.write(f"**Cultural message:** {row.get('message', '')}")
            st.write(f"**AI decision:** {row.get('ai_decision', '')}")
            st.write(f"**AI reflection:** {row.get('ai_reflection', '')}")
            st.write(f"**Final title:** {row.get('final_title', '')}")
            st.write(f"**Final framework:**\n\n{row.get('final_framework', '')}")
            st.write(f"**Final pitch:**\n\n{row.get('final_pitch', '')}")
            st.write(f"**Final AI-use reflection:**\n\n{row.get('final_ai_use_reflection', '')}")
            st.write(f"**Submission time:** {row.get('submission_time', '')}")


# -----------------------------
# Main app
# -----------------------------
init_db()
init_session()
show_header()

with st.sidebar:
    st.title("🎮 Quest Menu")
    st.write("Current group:")
    st.success(st.session_state.group_name if st.session_state.group_name else "Not registered")
    st.divider()
    show_progress()
    st.divider()
    st.caption("Tip: Complete the levels in order for the best learning experience.")

tabs = st.tabs(
    [
        "🏠 Home / Mission Briefing",
        "🏁 Level 1",
        "🕵️ Level 2",
        "✍️ Level 3",
        "🤖 Level 4",
        "🏆 Final Submission",
        "📈 Leaderboard",
        "📊 Teacher Dashboard",
    ]
)

with tabs[0]:
    page_home()

with tabs[1]:
    page_level1()

with tabs[2]:
    page_level2()

with tabs[3]:
    page_level3()

with tabs[4]:
    page_level4()

with tabs[5]:
    page_final_submission()

with tabs[6]:
    page_leaderboard()

with tabs[7]:
    page_teacher_dashboard()

st.markdown(
    """
    <div class="footer-note">
    🎮 Conflict Quest supports self-efficacy, learner engagement, game-based learning, AI-assisted learning, and production-oriented learning.
    AI-style feedback in this app is rule-based and does not generate complete student essays.
    </div>
    """,
    unsafe_allow_html=True,
)
