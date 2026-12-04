import streamlit as st
import pandas as pd
import plotly.express as px
import json

from src.database import AuditDatabase
from src.audit_engine import AuditEngine


# PAGE CONFIGURATION
st.set_page_config(
    page_title="VoiceGuard AI",
    page_icon="🛡️",
    layout="wide"
)


@st.cache_resource
def load_engine():
    return AuditEngine()


database = AuditDatabase()


# CUSTOM STYLING
st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: #F8FAFC;
}

[data-testid="stMetric"] {
    background-color: #172033;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #334155;
}

[data-testid="stMetricValue"] {
    color: #38BDF8;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

</style>
""", unsafe_allow_html=True)


# CHART CONFIGURATION
COLORS = {
    "PASS": "#22C55E",
    "FAIL": "#EF4444",
    "REVIEW": "#F59E0B"
}


def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        font_color="#F8FAFC",
        height=400,
        dragmode=False,
        margin=dict(l=40, r=30, t=60, b=40)
    )

    return fig


# SIDEBAR
st.sidebar.title("🛡️ VoiceGuard AI")

st.sidebar.caption(
    "Autonomous Voice Agent Safety Platform"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Policy Violations",
        "Agent Monitoring",
        "Audit Reports",
        "Upload & Audit"
    ]
)

if st.sidebar.button("Refresh Dashboard"):
    st.rerun()

st.sidebar.divider()

st.sidebar.info(
    "Hybrid Detection System\n\n"
    "• Rule Engine\n\n"
    "• Invariant Checker\n\n"
    "• Machine Learning"
)


# LOAD DATABASE RECORDS
records = database.get_all_results()
df = pd.DataFrame(records)

summary = database.get_summary()

total = summary["total_calls"]
passed = summary["passed"]
failed = summary["failed"]
review = summary["review_required"]

pass_rate = (
    passed / total * 100
    if total else 0
)


# ==========================================
# OVERVIEW PAGE
# ==========================================

if page == "Overview":

    st.title("🛡️ VoiceGuard AI")

    st.caption(
        "Continuous Safety Auditing & "
        "Invariant Verification"
    )

    st.divider()

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Calls", total)
    c2.metric("Passed", passed)
    c3.metric("Failed", failed)
    c4.metric("Needs Review", review)
    c5.metric("Pass Rate", f"{pass_rate:.1f}%")

    if df.empty:

        st.warning(
            "No audit records available. "
            "Run main.py or upload transcripts."
        )

    else:

        left, right = st.columns(2)

        status_df = pd.DataFrame({
            "Status": ["PASS", "FAIL", "REVIEW"],
            "Count": [passed, failed, review]
        })

        # DONUT CHART
        with left:

            pie_df = status_df[
                status_df["Count"] > 0
            ]

            fig = px.pie(
                pie_df,
                names="Status",
                values="Count",
                hole=0.6,
                color="Status",
                color_discrete_map=COLORS,
                title="Audit Status Distribution"
            )

            fig.update_traces(
                textinfo="percent+label",
                textposition="inside"
            )

            fig.add_annotation(
                text=f"{total}<br>Calls",
                x=0.5,
                y=0.5,
                font_size=20,
                showarrow=False
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                theme=None,
                config={"displayModeBar": False}
            )

        # CORRECTED BAR CHART
        with right:

            fig = px.bar(
                status_df,
                x="Status",
                y="Count",
                color="Status",
                color_discrete_map=COLORS,
                title="Call Audit Summary",
                text="Count",
                category_orders={
                    "Status": ["PASS", "FAIL", "REVIEW"]
                }
            )

            fig.update_layout(
                showlegend=False,
                bargap=0.35
            )

            fig.update_xaxes(
                tickangle=0,
                fixedrange=True
            )

            fig.update_yaxes(
                range=[
                    0,
                    max(
                        int(status_df["Count"].max()) * 1.3,
                        1
                    )
                ],
                fixedrange=True,
                rangemode="tozero"
            )

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                theme=None,
                config={"displayModeBar": False}
            )

        st.subheader("Recent Audit Activity")

        st.dataframe(
            df[[
                "call_id",
                "agent_id",
                "status",
                "violation_count",
                "ml_alert_count",
                "audited_at"
            ]].head(10),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "PASS means no violations or review "
            "signals were detected. It does not "
            "guarantee complete safety."
        )


# ==========================================
# POLICY VIOLATIONS PAGE
# ==========================================

elif page == "Policy Violations":

    st.title("🚨 Policy Violation Analysis")

    violations = []

    for record in records:

        items = json.loads(
            record["violations"] or "[]"
        )

        for item in items:

            violations.append({
                "Call ID": record["call_id"],
                "Agent ID": record["agent_id"],
                "Policy ID": item["policy_id"],
                "Policy": item.get("policy_name", ""),
                "Severity": item.get("severity", ""),
                "Source": item.get("source", ""),
                "Reason": item.get("reason", ""),
                "Turn": item.get("turn_index")
            })

    vdf = pd.DataFrame(violations)

    if vdf.empty:

        st.info("No policy violations recorded.")

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Detected Violations",
            len(vdf)
        )

        c2.metric(
            "Critical Violations",
            int((vdf["Severity"] == "CRITICAL").sum())
        )

        c3.metric(
            "Affected Calls",
            vdf["Call ID"].nunique()
        )

        left, right = st.columns(2)

        with left:

            policy_counts = (
                vdf["Policy ID"]
                .value_counts()
                .rename_axis("Policy")
                .reset_index(name="Count")
            )

            fig = px.bar(
                policy_counts,
                x="Policy",
                y="Count",
                color="Policy",
                text="Count",
                title="Violations by Policy"
            )

            fig.update_layout(showlegend=False)

            fig.update_yaxes(
                rangemode="tozero",
                fixedrange=True
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                theme=None
            )

        with right:

            fig = px.pie(
                vdf,
                names="Severity",
                hole=0.4,
                color="Severity",
                color_discrete_map={
                    "CRITICAL": "#EF4444",
                    "HIGH": "#F97316",
                    "MEDIUM": "#F59E0B",
                    "LOW": "#22C55E"
                },
                title="Severity Distribution"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                theme=None
            )

        selected = st.multiselect(
            "Filter by Severity",
            sorted(vdf["Severity"].unique())
        )

        if selected:

            vdf = vdf[
                vdf["Severity"].isin(selected)
            ]

        st.dataframe(
            vdf,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# AGENT MONITORING PAGE
# ==========================================

elif page == "Agent Monitoring":

    st.title("🤖 Agent Performance Monitoring")

    if df.empty:

        st.info("No agent records available.")

    else:

        agent_stats = (
            df.groupby("agent_id")
            .agg(
                Total_Calls=("call_id", "count"),
                Violations=("violation_count", "sum"),
                ML_Alerts=("ml_alert_count", "sum"),
                Failed_Calls=(
                    "status",
                    lambda x: (x == "FAIL").sum()
                ),
                Review_Calls=(
                    "status",
                    lambda x: (x == "REVIEW").sum()
                )
            )
            .reset_index()
        )

        agent_stats["Failure_Rate"] = (
            agent_stats["Failed_Calls"]
            / agent_stats["Total_Calls"]
            * 100
        ).round(2)

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Agents",
            len(agent_stats)
        )

        c2.metric(
            "Agents With Violations",
            int(
                (agent_stats["Violations"] > 0).sum()
            )
        )

        c3.metric(
            "Total ML Alerts",
            int(agent_stats["ML_Alerts"].sum())
        )

        fig = px.bar(
            agent_stats,
            x="agent_id",
            y="Violations",
            color="Failure_Rate",
            text="Violations",
            color_continuous_scale="OrRd",
            title="Agent-wise Policy Violations"
        )

        fig.update_yaxes(
            rangemode="tozero",
            fixedrange=True
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True,
            theme=None
        )

        st.dataframe(
            agent_stats,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# AUDIT REPORTS PAGE
# ==========================================

elif page == "Audit Reports":

    st.title("📋 Detailed Audit Reports")

    if df.empty:

        st.info("No audit reports available.")

    else:

        left, right = st.columns(2)

        with left:

            search = st.text_input(
                "Search Call ID or Agent ID"
            )

        with right:

            status = st.selectbox(
                "Filter Status",
                ["ALL", "PASS", "FAIL", "REVIEW"]
            )

        filtered = df.copy()

        if search:

            filtered = filtered[
                filtered["call_id"]
                .astype(str)
                .str.contains(
                    search,
                    case=False,
                    regex=False
                )
                |
                filtered["agent_id"]
                .astype(str)
                .str.contains(
                    search,
                    case=False,
                    regex=False
                )
            ]

        if status != "ALL":

            filtered = filtered[
                filtered["status"] == status
            ]

        st.metric(
            "Matching Records",
            len(filtered)
        )

        st.dataframe(
            filtered[[
                "call_id",
                "agent_id",
                "status",
                "violation_count",
                "ml_alert_count",
                "audited_at"
            ]],
            use_container_width=True,
            hide_index=True
        )

        # CSV export with spreadsheet formula protection
        export_df = filtered.copy()

        for column in export_df.select_dtypes(
            include=["object", "string"]
        ).columns:

            export_df[column] = export_df[column].map(
                lambda value:
                "'" + value
                if isinstance(value, str)
                and value.lstrip().startswith(
                    ("=", "+", "-", "@")
                )
                else value
            )

        st.download_button(
            "Download Audit Report",
            export_df.to_csv(index=False),
            file_name="voiceguard_audit_report.csv",
            mime="text/csv"
        )

        if not filtered.empty:

            selected_call = st.selectbox(
                "Inspect Call",
                filtered["call_id"].tolist()
            )

            record = filtered[
                filtered["call_id"] == selected_call
            ].iloc[0]

            st.subheader(
                f"Audit Details: {selected_call}"
            )

            if record["status"] == "PASS":

                st.success("PASS — No detected violations")

            elif record["status"] == "FAIL":

                st.error("FAIL — Policy violation detected")

            else:

                st.warning("REVIEW — Human review required")

            c1, c2 = st.columns(2)

            c1.metric(
                "Detected Violations",
                int(record["violation_count"])
            )

            c2.metric(
                "ML Review Alerts",
                int(record["ml_alert_count"])
            )

            with st.expander(
                "Detected Violations",
                expanded=True
            ):

                st.json(
                    json.loads(
                        record["violations"] or "[]"
                    )
                )

            with st.expander("ML Review Alerts"):

                st.json(
                    json.loads(
                        record["ml_alerts"] or "[]"
                    )
                )


# ==========================================
# UPLOAD AND AUDIT PAGE
# ==========================================

elif page == "Upload & Audit":

    st.title("📤 Upload Call Transcripts")

    st.write(
        "Upload JSONL call transcripts for "
        "automated safety auditing."
    )

    st.caption(
        "Use synthetic or authorized test data only. "
        "System authentication events must originate "
        "from a trusted source in production."
    )

    uploaded_file = st.file_uploader(
        "Choose JSONL file",
        type=["jsonl"]
    )

    with st.expander("View Expected JSON Format"):

        st.json({
            "call_id": "DEMO001",
            "agent_id": "A001",
            "turns": [
                {
                    "role": "customer",
                    "text": "Hello"
                },
                {
                    "role": "agent",
                    "text": "How can I help you?"
                }
            ]
        })

    if uploaded_file is not None:

        if st.button(
            "Start Safety Audit",
            type="primary"
        ):

            try:

                lines = uploaded_file.getvalue().decode(
                    "utf-8-sig"
                ).splitlines()

            except UnicodeDecodeError:

                st.error("Upload a valid UTF-8 JSONL file.")
                st.stop()

            lines = [
                (number, line)
                for number, line in enumerate(lines, 1)
                if line.strip()
            ]

            if not lines:

                st.error("Uploaded file is empty.")
                st.stop()

            engine = load_engine()

            progress = st.progress(0)

            processed = 0
            errors = 0

            upload_counts = {
                "PASS": 0,
                "FAIL": 0,
                "REVIEW": 0
            }

            seen_ids = set()

            for index, (line_number, line) in enumerate(lines):

                try:

                    call = json.loads(line)

                    if not isinstance(call, dict):

                        raise ValueError("Invalid call")

                    if (
                        not isinstance(call.get("call_id"), str)
                        or not call["call_id"].strip()
                        or not isinstance(call.get("agent_id"), str)
                        or not call["agent_id"].strip()
                        or not isinstance(call.get("turns"), list)
                        or not call["turns"]
                    ):

                        raise ValueError(
                            "Invalid call structure"
                        )

                    if call["call_id"] in seen_ids:

                        raise ValueError("Duplicate call ID")

                    for turn in call["turns"]:

                        if not isinstance(turn, dict):

                            raise ValueError("Invalid turn")

                        role = turn.get("role")

                        if role not in [
                            "customer", "agent", "system"
                        ]:

                            raise ValueError("Invalid role")

                        if role in ["customer", "agent"]:

                            if not isinstance(
                                turn.get("text"), str
                            ):

                                raise ValueError("Invalid text")

                        if role == "system":

                            if turn.get("event") not in [
                                "authentication_success",
                                "authentication_failed",
                                "authentication_expired",
                                "logout"
                            ]:

                                raise ValueError("Invalid event")

                    result = engine.audit_call(call)

                    database.save_result(result)

                    seen_ids.add(call["call_id"])

                    processed += 1

                    upload_counts[result["status"]] += 1

                except Exception:

                    errors += 1

                    st.warning(
                        f"Line {line_number}: "
                        "Invalid record or audit error"
                    )

                progress.progress(
                    (index + 1) / len(lines)
                )

            st.success(
                f"Audit completed: "
                f"{processed} calls processed."
            )

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Passed",
                upload_counts["PASS"]
            )

            c2.metric(
                "Failed",
                upload_counts["FAIL"]
            )

            c3.metric(
                "Review",
                upload_counts["REVIEW"]
            )

            c4.metric("Errors", errors)

            if errors:

                st.warning(
                    f"{errors} records could not be audited."
                )

            st.info(
                "Open Overview or Audit Reports "
                "to view the stored results."
            )


# FOOTER
st.sidebar.divider()

st.sidebar.caption(
    "VoiceGuard AI v1.0"
)

st.sidebar.caption(
    "Yubi Engineering Campus Challenge"
)