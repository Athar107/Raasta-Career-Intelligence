import os
import sys
from html import escape

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st


def render_job_matches(markdown, chunks):
    if not chunks:
        st.markdown(markdown)
        return

    for index, chunk in enumerate(chunks[:5], 1):
        metadata = chunk.get("metadata", {})
        fields = {}
        for line in chunk.get("text", "").splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip()] = value.strip()

        title = fields.get("Job") or "Role"
        company = fields.get("Company") or metadata.get("company") or "Company not specified"
        location = fields.get("Location") or "Location not specified"
        posted = metadata.get("date_posted") or "Not specified"
        link = metadata.get("link") or ""
        description = fields.get("Description") or ""
        if len(description) > 320:
            description = description[:317].rstrip() + "..."

        with st.container(border=True):
            heading, action = st.columns([4, 1], vertical_alignment="center")
            heading.markdown(
                f"### {index:02d}  {title}\n"
                f"<span style='color:#74817b;font-size:13px'>{escape(company)}</span>",
                unsafe_allow_html=True,
            )
            if link:
                action.link_button("View role ↗", link, use_container_width=True)

            location_col, posted_col = st.columns(2)
            location_col.markdown(
                f"**Location**  \n{escape(location)}"
            )
            posted_col.markdown(
                f"**Posted**  \n{escape(posted)}"
            )
            if description:
                st.markdown("**Role overview**")
                st.caption(description)

st.set_page_config(
    page_title="Raasta — Career intelligence",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #172d28;
        --muted: #74817b;
        --green: #164b3d;
        --green-dark: #10392f;
        --mint: #dcefe5;
        --lime: #d3ec8b;
        --paper: #f7f8f4;
        --line: #e6e9e3;
    }

    .stApp {
        background: var(--paper);
        color: var(--ink);
        overflow-x: hidden;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stMain"] .block-container {
        box-sizing: border-box;
        width: 100%;
        max-width: 1440px;
        padding: clamp(1rem, 3vw, 2.5rem) clamp(1rem, 3vw, 3.2rem) 4rem;
    }

    [data-testid="stMain"],
    [data-testid="stMain"] * {
        min-width: 0;
        box-sizing: border-box;
    }

    [data-testid="stMain"] img,
    [data-testid="stMain"] video,
    [data-testid="stMain"] iframe {
        max-width: 100%;
    }

    section[data-testid="stSidebar"] {
        background: #f0f3ed;
        border-right: 1px solid var(--line);
    }

    section[data-testid="stSidebar"] > div {
        padding: 1.8rem 1.25rem;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 0.1rem 0 2.4rem;
    }

    .brand-mark {
        display: grid;
        place-items: center;
        width: 42px;
        height: 42px;
        border-radius: 14px;
        background: var(--green);
        color: var(--lime);
        font-size: 21px;
    }

    .brand-name {
        color: var(--ink);
        font-size: 17px;
        font-weight: 800;
        letter-spacing: 0.13em;
    }

    .brand-subtitle {
        margin-top: 2px;
        color: var(--muted);
        font-size: 11px;
    }

    .sidebar-label, .eyebrow {
        color: #78877f;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
        display: none;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] > div {
        gap: 5px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        min-height: 44px;
        padding: 0.55rem 0.75rem;
        border-radius: 11px;
        color: #53625a;
        font-size: 14px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background: #e1ebe3;
        color: var(--green-dark);
        font-weight: 700;
    }

    .profile-card {
        margin: 1.15rem 0;
        padding: 16px;
        border: 1px solid #e1e7de;
        border-radius: 16px;
        background: #fafbf8;
    }

    .profile-name {
        margin-bottom: 3px;
        color: var(--ink);
        font-size: 15px;
        font-weight: 700;
    }

    .profile-detail {
        color: var(--muted);
        font-size: 12px;
        line-height: 1.65;
    }

    .page-kicker {
        margin: 0 0 0.55rem;
        color: #668075;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.17em;
        text-transform: uppercase;
    }

    .page-title {
        margin: 0;
        color: var(--ink);
        font-size: clamp(32px, 4vw, 48px);
        font-weight: 750;
        letter-spacing: -0.045em;
        line-height: 1.08;
    }

    .page-description {
        max-width: 680px;
        margin: 0.75rem 0 1.6rem;
        color: #75817b;
        font-size: 15px;
        line-height: 1.7;
    }

    .hero {
        position: relative;
        overflow: hidden;
        margin: 1.2rem 0 1.6rem;
        padding: 28px 32px;
        border-radius: 20px;
        background: linear-gradient(118deg, #123d33 0%, #1b5b48 62%, #26745a 100%);
        color: #f6f7ed;
    }

    .hero::after {
        position: absolute;
        top: -105px;
        right: 3%;
        width: 300px;
        height: 300px;
        border: 1px solid rgba(220, 239, 229, 0.15);
        border-radius: 50%;
        box-shadow: 0 0 0 34px rgba(220, 239, 229, 0.04),
                    0 0 0 70px rgba(220, 239, 229, 0.035);
        content: "";
        pointer-events: none;
    }

    .hero-kicker {
        margin-bottom: 9px;
        color: #cde4d5;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    .hero-title {
        max-width: 600px;
        margin: 0;
        color: #fffdf5;
        font-size: clamp(23px, 3vw, 34px);
        font-weight: 700;
        letter-spacing: -0.035em;
        line-height: 1.2;
    }

    .hero-copy {
        max-width: 600px;
        margin: 9px 0 0;
        color: #d5e5dc;
        font-size: 13px;
        line-height: 1.65;
    }

    .section-heading {
        margin: 1.5rem 0 0.25rem;
        color: var(--ink);
        font-size: 19px;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .section-copy {
        margin-bottom: 0.9rem;
        color: var(--muted);
        font-size: 13px;
    }

    .job-results {
        display: grid;
        gap: 14px;
        margin-top: 12px;
    }

    .job-card {
        width: 100%;
        overflow: hidden;
        border: 1px solid #dde5de;
        border-radius: 16px;
        background: #fff;
        box-shadow: 0 5px 18px rgba(23, 45, 40, 0.04);
    }

    .job-card-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        padding: 16px 18px;
        border-bottom: 1px solid #edf0ea;
    }

    .job-card-title-wrap {
        display: flex;
        align-items: center;
        min-width: 0;
        gap: 12px;
    }

    .job-index {
        display: grid;
        flex: 0 0 42px;
        width: 42px;
        height: 42px;
        place-items: center;
        border-radius: 12px;
        background: #edf4e9;
        color: var(--green);
        font-size: 12px;
        font-weight: 800;
    }

    .job-card h3 {
        margin: 0;
        color: var(--ink);
        font-size: 17px;
        line-height: 1.3;
    }

    .job-company {
        margin-top: 3px;
        color: var(--muted);
        font-size: 13px;
    }

    .job-link {
        flex: 0 0 auto;
        padding: 8px 11px;
        border-radius: 9px;
        background: var(--green);
        color: #fff !important;
        font-size: 12px;
        font-weight: 700;
        text-decoration: none;
    }

    .job-meta {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(120px, 0.35fr);
        border-bottom: 1px solid #edf0ea;
    }

    .job-meta span {
        padding: 10px 18px;
        color: #44574e;
        font-size: 13px;
    }

    .job-meta span + span {
        border-left: 1px solid #edf0ea;
    }

    .job-meta b {
        display: block;
        margin-bottom: 2px;
        color: #87958e;
        font-size: 10px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    .job-details {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .job-details section {
        min-width: 0;
        padding: 14px 18px 16px;
    }

    .job-details section + section {
        border-left: 1px solid #edf0ea;
    }

    .job-details h4 {
        margin: 0 0 7px;
        color: var(--ink);
        font-size: 12px;
        font-weight: 800;
    }

    .job-details ul {
        margin: 0;
        padding-left: 18px;
        color: #5d6c65;
        font-size: 12.5px;
        line-height: 1.55;
        overflow-wrap: anywhere;
    }

    [data-testid="stMarkdown"] table {
        width: 100%;
        table-layout: fixed;
        border-collapse: collapse;
    }

    [data-testid="stMarkdown"] th,
    [data-testid="stMarkdown"] td {
        padding: 10px 12px;
        vertical-align: top;
        overflow-wrap: anywhere;
        word-break: normal;
        white-space: normal;
    }

    .suggestion-card {
        min-height: 72px;
        padding: 13px 15px;
        border: 1px solid var(--line);
        border-radius: 14px;
        background: #fff;
        color: #485a51;
        font-size: 13px;
        line-height: 1.55;
    }

    .skill-chip {
        display: inline-block;
        margin: 4px 5px 4px 0;
        padding: 6px 10px;
        border: 1px solid #dfe9df;
        border-radius: 999px;
        background: #f4f8f1;
        color: #345b49;
        font-size: 12px;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid #e8ebe5;
        border-radius: 16px;
        background: #fff;
    }

    [data-testid="stChatInput"] {
        border-color: #dce3db;
        border-radius: 16px;
        background: #fff;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdown"],
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] code,
    [data-testid="stChatMessage"] pre {
        overflow-wrap: anywhere;
        word-break: break-word;
    }

    div.stButton > button {
        min-height: 42px;
        border: 1px solid #dce3db;
        border-radius: 11px;
        background: #fff;
        color: #28473a;
        font-weight: 650;
        transition: border-color 120ms ease, background 120ms ease;
    }

    div.stButton > button:hover {
        border-color: #8eac98;
        background: #f5f8f3;
        color: var(--green-dark);
    }

    div.stButton > button[kind="primary"] {
        border-color: var(--green);
        background: var(--green);
        color: #fff;
    }

    div.stButton > button[kind="primary"]:hover {
        border-color: #21634f;
        background: #21634f;
        color: #fff;
    }

    [data-testid="stFileUploader"] section {
        border: 1px dashed #b9c9bb;
        border-radius: 16px;
        background: #fbfcf9;
    }

    div[data-testid="stMetric"] {
        padding: 14px 16px;
        border: 1px solid var(--line);
        border-radius: 14px;
        background: #fff;
    }

    div[data-testid="stMetricLabel"] {
        color: #75817b;
    }

    @media (max-width: 900px) {
        [data-testid="stMain"] .block-container {
            padding: 1.25rem 1.25rem 3rem;
        }

        .hero {
            padding: 22px 24px;
        }
    }

    @media (max-width: 640px) {
        [data-testid="stMain"] .block-container {
            padding: 1rem 0.85rem 2.5rem;
        }

        .job-card-head {
            align-items: flex-start;
        }

        .job-meta,
        .job-details {
            grid-template-columns: 1fr;
        }

        .job-meta span + span,
        .job-details section + section {
            border-left: 0;
            border-top: 1px solid #edf0ea;
        }

        .page-kicker {
            font-size: 9px;
            letter-spacing: 0.12em;
        }

        .page-title {
            font-size: clamp(29px, 8vw, 38px);
        }

        .page-description {
            margin-bottom: 1.1rem;
            font-size: 14px;
        }

        .hero {
            margin: 0.8rem 0 1.2rem;
            padding: 18px;
            border-radius: 16px;
        }

        .hero::after {
            right: -200px;
            opacity: 0.5;
        }

        .hero-title {
            font-size: clamp(21px, 6vw, 28px);
        }

        .section-heading {
            font-size: 17px;
        }

        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap;
            gap: 0.65rem;
        }

        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            flex: 1 1 100% !important;
            width: 100% !important;
        }

        [data-testid="stRadio"] > div[role="radiogroup"] {
            flex-wrap: wrap;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "profile" not in st.session_state:
    st.session_state.profile = None


def show_page_heading(kicker, title, description):
    st.markdown(
        f"""
        <div class="page-kicker">{kicker}</div>
        <h1 class="page-title">{title}</h1>
        <p class="page-description">{description}</p>
        """,
        unsafe_allow_html=True,
    )


with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-mark">↗</div>
            <div>
                <div class="brand-name">RAASTA</div>
                <div class="brand-subtitle">A clearer way forward</div>
            </div>
        </div>
        <div class="sidebar-label">YOUR WORKSPACE</div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Workspace",
        ["Career chat", "CV workspace"],
        format_func=lambda item: {
            "Career chat": "✳  Career chat",
            "CV workspace": "▤  CV workspace",
        }[item],
        label_visibility="collapsed",
    )

    st.markdown(
        '<div class="sidebar-label" style="margin-top: 1.6rem;">YOUR PROFILE</div>',
        unsafe_allow_html=True,
    )
    if st.session_state.profile:
        profile = st.session_state.profile
        skills = ", ".join(
            escape(str(skill)) for skill in profile.get("skills", [])[:4]
        ) or "No skills listed"
        st.markdown(
            f"""
            <div class="profile-card">
                <div class="profile-name">{escape(str(profile.get("name", "Your profile")))}</div>
                <div class="profile-detail">{escape(str(profile.get("current_role", "Role not set")))}<br>
                {escape(str(profile.get("level", "Level not set")))} · {escape(str(profile.get("field", "Field not set")))}<br>
                {skills}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Remove CV profile", use_container_width=True):
            st.session_state.profile = None
            st.session_state.pop("job_result", None)
            st.session_state.pop("prep_result", None)
            st.session_state.pop("cv_gap_result", None)
            st.rerun()
    else:
        st.caption("Upload a CV to get role and skill recommendations tailored to you.")

    if st.button("Start a fresh conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown(
        """
        <div style="margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #dfe5dc;
                    color: #7a867f; font-size: 11px; line-height: 1.7;">
            BUILT FOR THE PAKISTANI TECH COMMUNITY<br>
            Thoughtful guidance, grounded in local opportunities.
        </div>
        """,
        unsafe_allow_html=True,
    )


if page == "Career chat":
    show_page_heading(
        "RAASTA  /  CAREER GUIDE",
        "Find your next step.",
        "Explore local tech roles, make sense of interview prep, or ask a career question — in English or Roman Urdu.",
    )
    st.markdown(
        """
        <section class="hero">
            <div class="hero-kicker">Your career, with more direction</div>
            <h2 class="hero-title">A little clarity can change the whole journey.</h2>
            <p class="hero-copy">Ask about Pakistan's tech market and get practical guidance
            grounded in local jobs and interview resources.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    category_label = st.radio(
        "Choose a focus",
        ["Everything", "Jobs", "Interview prep"],
        horizontal=True,
        label_visibility="collapsed",
    )
    category = {
        "Everything": None,
        "Jobs": "job",
        "Interview prep": "interview",
    }[category_label]

    if not st.session_state.messages:
        st.markdown('<div class="section-heading">A few good places to start</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-copy">Choose a prompt, or ask something of your own.</div>',
            unsafe_allow_html=True,
        )
        suggestions = [
            "Find junior software roles in Lahore",
            "What should I prepare for a Python interview?",
            "How can I build a stronger AI/ML portfolio?",
        ]
        suggestion_columns = st.columns(3)
        for i, (column, suggestion) in enumerate(zip(suggestion_columns, suggestions)):
            with column:
                st.markdown(f'<div class="suggestion-card">{suggestion}</div>', unsafe_allow_html=True)
                if st.button("Ask this  ↗", key=f"suggestion_{i}", use_container_width=True):
                    st.session_state.pending_prompt = suggestion
                    st.rerun()

    for message in st.session_state.messages:
        avatar = "🧭" if message["role"] == "assistant" else "🙂"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    question = st.chat_input("Ask about roles, skills or interviews…")
    question = st.session_state.pop("pending_prompt", None) or question
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user", avatar="🙂"):
            st.markdown(question)

        history = [
            {"role": message["role"], "content": message["content"]}
            for message in st.session_state.messages[:-1]
        ]
        with st.chat_message("assistant", avatar="🧭"):
            with st.spinner("Looking through local career resources…"):
                try:
                    from src.pipeline.rag_pipeline import answer_question

                    answer, sources = answer_question(
                        question,
                        history=history,
                        category=category,
                        profile=st.session_state.profile,
                    )
                except Exception as exc:
                    st.error(f"That didn’t work. Please try again. Details: {exc}")
                    answer, sources = None, []
            if answer is not None:
                st.markdown(answer)

        if answer is not None:
            st.session_state.messages.append(
                {"role": "assistant", "content": answer, "sources": sources}
            )

elif page == "CV workspace":
    show_page_heading(
        "RAASTA  /  YOUR NEXT MOVE",
        "Make your experience count.",
        "Turn your CV into a clearer picture of your strengths, relevant openings and what to prepare next.",
    )
    st.markdown(
        """
        <section class="hero">
            <div class="hero-kicker">Personalised career tools</div>
            <h2 class="hero-title">Start with what you already bring.</h2>
            <p class="hero-copy">Upload a PDF CV to map your skills and experience to
            relevant opportunities and interview preparation.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    uploaded_cv = st.file_uploader(
        "Choose your CV",
        type=["pdf"],
        help="PDF files only. Your CV is used to prepare recommendations for this session.",
    )
    if uploaded_cv and st.button("Analyse my CV", type="primary", use_container_width=False):
        with st.spinner("Reading your experience and building your profile…"):
            try:
                from src.profile.cv_profile import parse_profile

                st.session_state.profile = parse_profile(uploaded_cv)
                st.session_state.pop("job_result", None)
                st.session_state.pop("prep_result", None)
                st.session_state.pop("cv_gap_result", None)
                st.rerun()
            except Exception as exc:
                st.error(f"We couldn’t analyse this CV. Please check the PDF and try again. Details: {exc}")

    profile = st.session_state.profile
    if profile:
        st.markdown('<div class="section-heading">Your career snapshot</div>', unsafe_allow_html=True)
        st.markdown(
            f"### {profile.get('name', 'Candidate')}  \n"
            f"{profile.get('current_role', 'Role not set')} · {profile.get('field', 'Field not set')}"
        )
        metric_columns = st.columns(3)
        metric_columns[0].metric("Experience", f"{profile.get('experience_years', 0)} years")
        metric_columns[1].metric("Career level", profile.get("level", "—").title())
        metric_columns[2].metric("Specialism", profile.get("field", "—"))

        if profile.get("summary"):
            st.markdown(f"> {profile['summary']}")
        skills = profile.get("skills", [])
        if skills:
            st.markdown(
                '<div class="section-heading">Your skills</div>'
                    + "".join(
                        f'<span class="skill-chip">{escape(str(skill))}</span>'
                        for skill in skills
                    ),
                unsafe_allow_html=True,
            )

        st.markdown('<div class="section-heading">Put your profile to work</div>', unsafe_allow_html=True)
        job_column, prep_column, cv_column = st.columns(3)
        if job_column.button("Explore matching roles  ↗", type="primary", use_container_width=True):
            with st.spinner("Finding relevant local opportunities…"):
                try:
                    from src.pipeline.rag_pipeline import recommend_jobs

                    st.session_state.prep_result = None
                    st.session_state.cv_gap_result = None
                    st.session_state.job_result = recommend_jobs(profile)
                except Exception as exc:
                    st.error(f"We couldn’t find matching roles. Details: {exc}")
        if prep_column.button("Build interview prep  ↗", use_container_width=True):
            with st.spinner("Preparing a focused interview guide…"):
                try:
                    from src.pipeline.rag_pipeline import interview_prep

                    st.session_state.job_result = None
                    st.session_state.cv_gap_result = None
                    st.session_state.prep_result = interview_prep(profile)
                except Exception as exc:
                    st.error(f"We couldn’t build the preparation guide. Details: {exc}")
        if cv_column.button("Check CV gaps  ↗", use_container_width=True):
            with st.spinner("Comparing your CV with current job requirements…"):
                try:
                    from src.pipeline.rag_pipeline import cv_gap_analysis

                    st.session_state.job_result = None
                    st.session_state.prep_result = None
                    st.session_state.cv_gap_result = cv_gap_analysis(profile)
                except Exception as exc:
                    st.error(f"We couldn’t analyse CV gaps. Details: {exc}")

        if st.session_state.get("job_result"):
            st.markdown('<div class="section-heading">Roles worth a closer look</div>', unsafe_allow_html=True)
            render_job_matches(
                st.session_state.job_result[0],
                st.session_state.job_result[1],
            )

        if st.session_state.get("prep_result"):
            st.markdown('<div class="section-heading">Your interview field guide</div>', unsafe_allow_html=True)
            st.markdown(st.session_state.prep_result[0])

        if st.session_state.get("cv_gap_result"):
            st.markdown('<div class="section-heading">CV gap analysis</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="section-copy">Compare your existing CV against current job requirements and apply only truthful changes.</div>',
                unsafe_allow_html=True,
            )
            st.markdown(st.session_state.cv_gap_result[0])
