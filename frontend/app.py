import re
import requests
import streamlit as st


# =========================================================
# CONFIGURATION
# =========================================================

API_BASE_URL = "http://127.0.0.1:8000"


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Enterprise AI Research Agent",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 2.35rem;
        font-weight: 750;
        margin-bottom: 0.15rem;
        letter-spacing: -0.5px;
    }

    .subtitle {
        color: #6b7280;
        font-size: 1.05rem;
        margin-bottom: 1.8rem;
    }

    .section-title {
        font-size: 1.35rem;
        font-weight: 700;
        margin-top: 1.2rem;
        margin-bottom: 0.9rem;
    }

    .kpi-card {
        padding: 1rem 1.1rem;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.22);
        background: rgba(128,128,128,0.035);
        min-height: 105px;
    }

    .kpi-label {
        font-size: 0.82rem;
        color: #6b7280;
        margin-bottom: 0.35rem;
    }

    .kpi-value {
        font-size: 1.65rem;
        font-weight: 750;
    }

    .finding-card {
        padding: 1rem 1.1rem;
        margin-bottom: 0.8rem;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.22);
        background: rgba(128,128,128,0.025);
    }

    .finding-number {
        font-size: 0.78rem;
        font-weight: 700;
        color: #6b7280;
        margin-bottom: 0.35rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .finding-claim {
        font-size: 1rem;
        font-weight: 650;
        line-height: 1.5;
    }

    .source-card {
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.20);
        margin-bottom: 0.7rem;
    }

    .source-title {
        font-weight: 650;
        margin-bottom: 0.3rem;
    }

    .comparison-card {
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.20);
        margin-bottom: 0.8rem;
    }

    .relationship-label {
        font-size: 0.78rem;
        font-weight: 750;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-bottom: 0.6rem;
    }

    .status-success {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 650;
        background: rgba(34,197,94,0.12);
    }

    .status-warning {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 650;
        background: rgba(245,158,11,0.14);
    }

    .status-failed {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 650;
        background: rgba(239,68,68,0.12);
    }

    .metadata {
        color: #6b7280;
        font-size: 0.82rem;
    }

    .empty-state {
        padding: 1.2rem;
        border-radius: 12px;
        border: 1px dashed rgba(128,128,128,0.35);
        color: #6b7280;
        text-align: center;
    }

    section[data-testid="stSidebar"] {
        border-right: 1px solid rgba(128,128,128,0.18);
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def clean_list_items(text):
    """Convert newline-separated report text into clean items."""

    if not text:
        return []

    items = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        line = re.sub(
            r"^[-*•]\s*",
            "",
            line,
        )

        if line:
            items.append(line)

    return items


def status_badge(status):
    """Return HTML status badge."""

    normalized = (
        status
        .lower()
        .replace("_", " ")
    )

    if "completed with warnings" in normalized:

        css_class = "status-warning"

    elif "failed" in normalized:

        css_class = "status-failed"

    else:

        css_class = "status-success"

    return (
        f'<span class="{css_class}">'
        f"{normalized.title()}"
        "</span>"
    )


def relationship_label(relationship):
    """Format comparison relationship."""

    if not relationship:
        return "UNKNOWN"

    return relationship.upper()


# =========================================================
# API FUNCTIONS
# =========================================================

def get_research(project_id):

    response = requests.get(
        f"{API_BASE_URL}/research/{project_id}",
        timeout=60,
    )

    response.raise_for_status()

    return response.json()


def get_research_history():

    response = requests.get(
        f"{API_BASE_URL}/research/projects",
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def run_research(question, max_results):

    response = requests.post(
        f"{API_BASE_URL}/research",
        json={
            "question": question,
            "max_results": max_results,
        },
        timeout=600,
    )

    response.raise_for_status()

    return response.json()


# =========================================================
# REPORT DOWNLOAD
# =========================================================

def build_report_text(data):

    project = data["project"]
    report = data.get("report")

    if not report:
        return "No report available."

    lines = []

    lines.append(
        "ENTERPRISE AI RESEARCH REPORT"
    )

    lines.append("=" * 60)
    lines.append("")

    lines.append(
        "RESEARCH QUESTION"
    )

    lines.append(
        project["question"]
    )

    lines.append("")

    lines.append("STATUS")

    lines.append(
        project["status"]
    )

    lines.append("")

    lines.append(
        "EXECUTIVE SUMMARY"
    )

    lines.append(
        report["executive_summary"]
    )

    lines.append("")

    lines.append(
        "KEY FINDINGS"
    )

    for index, item in enumerate(
        clean_list_items(
            report.get(
                "key_findings",
                "",
            )
        ),
        start=1,
    ):

        lines.append(
            f"{index}. {item}"
        )

    lines.append("")

    lines.append(
        "AGREEMENTS"
    )

    for item in clean_list_items(
        report.get(
            "agreements",
            "",
        )
    ):

        lines.append(
            f"- {item}"
        )

    lines.append("")

    lines.append(
        "CONTRADICTIONS"
    )

    contradictions = clean_list_items(
        report.get(
            "contradictions",
            "",
        )
    )

    if contradictions:

        for item in contradictions:

            lines.append(
                f"- {item}"
            )

    else:

        lines.append(
            "None identified."
        )

    lines.append("")

    lines.append(
        "UNCERTAINTIES"
    )

    for item in clean_list_items(
        report.get(
            "uncertainties",
            "",
        )
    ):

        lines.append(
            f"- {item}"
        )

    lines.append("")

    lines.append(
        "BUSINESS IMPLICATIONS"
    )

    for item in clean_list_items(
        report.get(
            "business_implications",
            "",
        )
    ):

        lines.append(
            f"- {item}"
        )

    lines.append("")

    lines.append(
        "CONCLUSION"
    )

    lines.append(
        report["conclusion"]
    )

    return "\n".join(lines)


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">'
    "🔎 Enterprise AI Research Agent"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    "Evidence-grounded enterprise research and intelligence platform"
    "</div>",
    unsafe_allow_html=True,
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.header(
        "Research Controls"
    )

    max_results = st.slider(
        "Maximum sources",
        min_value=1,
        max_value=10,
        value=3,
    )

    st.divider()

    # -----------------------------------------------------
    # RESEARCH HISTORY
    # -----------------------------------------------------

    st.subheader(
        "📚 Research History"
    )

    try:

        history = get_research_history()

        if history:

            project_options = {
                (
                    f"#{project['id']} — "
                    f"{project['question']}"
                ):
                    project["id"]

                for project in history
            }

            selected_label = st.selectbox(
                "Select a research project",
                options=list(
                    project_options.keys()
                ),
            )

            selected_project_id = (
                project_options[
                    selected_label
                ]
            )

            selected_project = next(
                (
                    project
                    for project in history
                    if project["id"]
                    == selected_project_id
                ),
                None,
            )

            if selected_project:

                status = (
                    selected_project[
                        "status"
                    ]
                    .replace(
                        "_",
                        " ",
                    )
                    .title()
                )

                st.caption(
                    f"Status: {status}"
                )

                st.caption(
                    f"Created: "
                    f"{selected_project['created_at']}"
                )

            if st.button(
                "📂 Load Selected Research",
                use_container_width=True,
            ):

                st.session_state[
                    "project_id"
                ] = selected_project_id

                st.rerun()

        else:

            st.info(
                "No research projects found."
            )

    except requests.exceptions.ConnectionError:

        st.warning(
            "FastAPI backend is not reachable."
        )

    except Exception as exc:

        st.warning(
            "Could not load research "
            f"history: {exc}"
        )

    st.divider()

    # -----------------------------------------------------
    # ARCHITECTURE
    # -----------------------------------------------------

    st.subheader(
        "Architecture"
    )

    st.markdown(
        """
        🔍 **Search**

        ↓

        🌐 **Web Sources**

        ↓

        🤖 **Gemini**

        ↓

        🧠 **Findings**

        ↓

        🔗 **Comparison**

        ↓

        📋 **Conclusion**

        ↓

        🗄️ **MySQL**
        """
    )

    st.divider()

    st.markdown(
        '<div class="metadata">'
        "Enterprise AI Research Agent v1.0"
        "</div>",
        unsafe_allow_html=True,
    )


# =========================================================
# NEW RESEARCH
# =========================================================

st.markdown(
    '<div class="section-title">'
    "🚀 New Research"
    "</div>",
    unsafe_allow_html=True,
)

question = st.text_area(
    "Research question",
    placeholder=(
        "Example: How is AI transforming "
        "customer service?"
    ),
    height=105,
    label_visibility="collapsed",
)

run_button = st.button(
    "🚀 Run New Research",
    type="primary",
    use_container_width=True,
)


if run_button:

    if not question.strip():

        st.warning(
            "Please enter a research question first."
        )

    else:

        with st.spinner(
            "Searching sources, collecting evidence, "
            "and analyzing with Gemini..."
        ):

            try:

                result = run_research(
                    question.strip(),
                    max_results,
                )

                st.session_state[
                    "project_id"
                ] = result[
                    "project_id"
                ]

                st.success(
                    "Research completed successfully."
                )

                st.rerun()

            except requests.exceptions.ConnectionError:

                st.error(
                    "Could not connect to FastAPI. "
                    "Make sure Uvicorn is running."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The research request timed out."
                )

            except requests.exceptions.HTTPError as exc:

                st.error(
                    f"API request failed: {exc}"
                )

            except Exception as exc:

                st.error(
                    f"Unexpected error: {exc}"
                )


# =========================================================
# CURRENT PROJECT
# =========================================================

project_id = st.session_state.get(
    "project_id"
)


if not project_id:

    st.info(
        "Enter a research question or load "
        "an existing project from the sidebar."
    )

    st.stop()


try:

    data = get_research(
        int(project_id)
    )

except requests.exceptions.ConnectionError:

    st.error(
        "FastAPI backend is not reachable."
    )

    st.stop()

except requests.exceptions.HTTPError:

    st.error(
        "Could not retrieve this research project."
    )

    st.stop()

except Exception as exc:

    st.error(
        f"Could not load research: {exc}"
    )

    st.stop()


# =========================================================
# DATA
# =========================================================

project = data["project"]

sources = data["sources"]

findings = data["findings"]

comparisons = data["comparisons"]

report = data.get("report")


collected_sources = [
    source
    for source in sources
    if source.get(
        "status"
    ) == "collected"
]


failed_sources = [
    source
    for source in sources
    if source.get(
        "status"
    ) != "collected"
]


source_lookup = {
    source["id"]: source
    for source in sources
}


finding_lookup = {
    finding["id"]: finding
    for finding in findings
}


# =========================================================
# PROJECT HEADER
# =========================================================

header_left, header_right = st.columns(
    [4, 1]
)


with header_left:

    st.markdown(
        f"### {project['title']}"
    )

    st.markdown(
        f'<div class="metadata">'
        f"Project ID: {project['id']} "
        f"• Created: {project['created_at']}"
        f"</div>",
        unsafe_allow_html=True,
    )


with header_right:

    st.markdown(
        status_badge(
            project["status"]
        ),
        unsafe_allow_html=True,
    )


# =========================================================
# KPI DASHBOARD
# =========================================================

st.markdown(
    '<div class="section-title">'
    "📊 Research Overview"
    "</div>",
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)


with k1:

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">
                SOURCES COLLECTED
            </div>
            <div class="kpi-value">
                {len(collected_sources)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


with k2:

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">
                AI FINDINGS
            </div>
            <div class="kpi-value">
                {len(findings)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


with k3:

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">
                COMPARISONS
            </div>
            <div class="kpi-value">
                {len(comparisons)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


with k4:

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">
                FAILED SOURCES
            </div>
            <div class="kpi-value">
                {len(failed_sources)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# RESEARCH QUESTION
# =========================================================

st.markdown(
    '<div class="section-title">'
    "🎯 Research Question"
    "</div>",
    unsafe_allow_html=True,
)

st.info(
    project["question"]
)


# =========================================================
# WORKSPACE TABS
# =========================================================

overview_tab, evidence_tab, comparison_tab, sources_tab = (
    st.tabs(
        [
            "📊 Overview",
            "🔎 Evidence",
            "🔗 Comparisons",
            "📚 Sources",
        ]
    )
)


# =========================================================
# OVERVIEW TAB
# =========================================================

with overview_tab:

    if report:

        # -------------------------------------------------
        # Executive Summary
        # -------------------------------------------------

        st.markdown(
            '<div class="section-title">'
            "📋 Executive Summary"
            "</div>",
            unsafe_allow_html=True,
        )

        st.write(
            report["executive_summary"]
        )


        # -------------------------------------------------
        # Key Findings
        # -------------------------------------------------

        st.markdown(
            '<div class="section-title">'
            "🧠 Key Findings"
            "</div>",
            unsafe_allow_html=True,
        )

        key_findings = clean_list_items(
            report.get(
                "key_findings",
                "",
            )
        )

        if key_findings:

            for index, item in enumerate(
                key_findings,
                start=1,
            ):

                st.markdown(
                    f"""
                    <div class="finding-card">

                        <div class="finding-number">
                            FINDING {index}
                        </div>

                        <div class="finding-claim">
                            {item}
                        </div>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        else:

            st.markdown(
                '<div class="empty-state">'
                "No key findings available."
                "</div>",
                unsafe_allow_html=True,
            )


        # -------------------------------------------------
        # Agreements / Contradictions
        # -------------------------------------------------

        left, right = st.columns(2)


        with left:

            st.markdown(
                '<div class="section-title">'
                "🤝 Agreements"
                "</div>",
                unsafe_allow_html=True,
            )

            agreements = clean_list_items(
                report.get(
                    "agreements",
                    "",
                )
            )

            if agreements:

                for index, item in enumerate(
                    agreements,
                    start=1,
                ):

                    st.markdown(
                        f"**{index}.** {item}"
                    )

            else:

                st.caption(
                    "No agreements identified."
                )


        with right:

            st.markdown(
                '<div class="section-title">'
                "⚠️ Contradictions"
                "</div>",
                unsafe_allow_html=True,
            )

            contradictions = clean_list_items(
                report.get(
                    "contradictions",
                    "",
                )
            )

            if contradictions:

                for index, item in enumerate(
                    contradictions,
                    start=1,
                ):

                    st.markdown(
                        f"**{index}.** {item}"
                    )

            else:

                st.caption(
                    "No contradictions identified."
                )


        # -------------------------------------------------
        # Uncertainties
        # -------------------------------------------------

        st.markdown(
            '<div class="section-title">'
            "❓ Uncertainties"
            "</div>",
            unsafe_allow_html=True,
        )

        uncertainties = clean_list_items(
            report.get(
                "uncertainties",
                "",
            )
        )

        if uncertainties:

            for index, item in enumerate(
                uncertainties,
                start=1,
            ):

                st.markdown(
                    f"**{index}.** {item}"
                )

        else:

            st.caption(
                "No major uncertainties identified."
            )


        # -------------------------------------------------
        # Business Implications
        # -------------------------------------------------

        st.markdown(
            '<div class="section-title">'
            "💼 Business Implications"
            "</div>",
            unsafe_allow_html=True,
        )

        implications = clean_list_items(
            report.get(
                "business_implications",
                "",
            )
        )

        if implications:

            for index, item in enumerate(
                implications,
                start=1,
            ):

                st.markdown(
                    f"**{index}.** {item}"
                )

        else:

            st.caption(
                "No business implications available."
            )


        # -------------------------------------------------
        # Conclusion
        # -------------------------------------------------

        st.markdown(
            '<div class="section-title">'
            "🎯 Conclusion"
            "</div>",
            unsafe_allow_html=True,
        )

        st.success(
            report["conclusion"]
        )


        # -------------------------------------------------
        # Export
        # -------------------------------------------------

        st.markdown(
            '<div class="section-title">'
            "📥 Export"
            "</div>",
            unsafe_allow_html=True,
        )

        report_text = build_report_text(
            data
        )

        st.download_button(
            label="📄 Download Research Report",
            data=report_text,
            file_name=(
                f"research_report_"
                f"{project['id']}.txt"
            ),
            mime="text/plain",
            use_container_width=True,
        )

    else:

        st.markdown(
            '<div class="empty-state">'
            "The research report has not been generated yet."
            "</div>",
            unsafe_allow_html=True,
        )


# =========================================================
# EVIDENCE TAB
# =========================================================

with evidence_tab:

    st.markdown(
        '<div class="section-title">'
        "🔎 Evidence & Findings"
        "</div>",
        unsafe_allow_html=True,
    )

    if findings:

        for index, finding in enumerate(
            findings,
            start=1,
        ):

            source = source_lookup.get(
                finding["source_id"]
            )

            source_title = (
                source["title"]
                if source
                else "Unknown source"
            )

            confidence = finding.get(
                "confidence",
                "unknown",
            )

            with st.expander(
                f"Finding #{index}  •  "
                f"{finding['claim']}"
            ):

                st.markdown(
                    "### Claim"
                )

                st.write(
                    finding["claim"]
                )

                st.markdown(
                    "### Evidence"
                )

                st.info(
                    finding["evidence"]
                )

                st.markdown(
                    f"**Confidence:** "
                    f"`{confidence}`"
                )

                st.markdown(
                    f"**Source:** "
                    f"{source_title}"
                )

                if source and source.get(
                    "url"
                ):

                    st.link_button(
                        "🔗 Open Source",
                        source["url"],
                    )

    else:

        st.markdown(
            '<div class="empty-state">'
            "No findings available."
            "</div>",
            unsafe_allow_html=True,
        )


# =========================================================
# COMPARISONS TAB
# =========================================================

with comparison_tab:

    st.markdown(
        '<div class="section-title">'
        "🔗 Cross-Source Comparisons"
        "</div>",
        unsafe_allow_html=True,
    )

    if comparisons:

        for comparison in comparisons:

            relationship = (
                relationship_label(
                    comparison.get(
                        "relationship"
                    )
                )
            )

            finding_a = finding_lookup.get(
                comparison[
                    "finding_a_id"
                ]
            )

            finding_b = finding_lookup.get(
                comparison[
                    "finding_b_id"
                ]
            )

            st.markdown(
                f"""
                <div class="comparison-card">

                    <div class="relationship-label">
                        {relationship}
                        &nbsp; • &nbsp;
                        Finding
                        {comparison['finding_a_id']}
                        ↔
                        Finding
                        {comparison['finding_b_id']}
                    </div>

                </div>
                """,
                unsafe_allow_html=True,
            )

            col_a, col_b = st.columns(2)


            with col_a:

                st.markdown(
                    "**Finding A**"
                )

                if finding_a:

                    st.write(
                        finding_a["claim"]
                    )

                else:

                    st.caption(
                        "Finding not available."
                    )


            with col_b:

                st.markdown(
                    "**Finding B**"
                )

                if finding_b:

                    st.write(
                        finding_b["claim"]
                    )

                else:

                    st.caption(
                        "Finding not available."
                    )


            st.markdown(
                "**AI Analysis**"
            )

            st.write(
                comparison[
                    "explanation"
                ]
            )

            st.caption(
                "Confidence: "
                + comparison.get(
                    "confidence",
                    "unknown",
                )
            )

            st.divider()

    else:

        st.markdown(
            '<div class="empty-state">'
            "No cross-source relationships identified."
            "</div>",
            unsafe_allow_html=True,
        )


# =========================================================
# SOURCES TAB
# =========================================================

with sources_tab:

    st.markdown(
        '<div class="section-title">'
        "📚 Research Sources"
        "</div>",
        unsafe_allow_html=True,
    )


    # -----------------------------------------------------
    # Collected Sources
    # -----------------------------------------------------

    if collected_sources:

        st.markdown(
            "### ✅ Collected Sources"
        )

        for source in collected_sources:

            st.markdown(
                f"""
                <div class="source-card">

                    <div class="source-title">
                        🌐 {source['title']}
                    </div>

                    <div class="metadata">
                        Source ID: {source['id']}
                        &nbsp;•&nbsp;
                        Type:
                        {source.get(
                            'source_type',
                            'web'
                        )}
                    </div>

                </div>
                """,
                unsafe_allow_html=True,
            )

            if source.get("url"):

                st.link_button(
                    "🔗 Open Source",
                    source["url"],
                )


    # -----------------------------------------------------
    # Failed Sources
    # -----------------------------------------------------

    if failed_sources:

        st.markdown(
            "### ⚠️ Failed Sources"
        )

        for source in failed_sources:

            st.warning(
                f"**{source['title']}**\n\n"
                f"Status: "
                f"{source.get(
                    'status',
                    'unknown'
                ).replace(
                    '_',
                    ' '
                ).title()}"
            )

            if source.get("url"):

                st.link_button(
                    "🔗 Try Source",
                    source["url"],
                )

    if not sources:

        st.markdown(
            '<div class="empty-state">'
            "No research sources available."
            "</div>",
            unsafe_allow_html=True,
        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:#6b7280;
        font-size:0.8rem;
    ">
        Enterprise AI Research Agent •
        Evidence-grounded research •
        Gemini • MySQL • FastAPI • Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)