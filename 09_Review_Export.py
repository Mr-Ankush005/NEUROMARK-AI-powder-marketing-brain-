from datetime import datetime, timezone
import json
import streamlit as st

WORKFLOW_KEY_CANDIDATES = {
    "Brand Profile": ["brand_profile", "brand", "active_brand"],
    "Campaign Brief": ["campaign_brief", "brief", "active_brief"],
    "Campaign Strategy": ["campaign_strategy", "strategy", "active_strategy"],
    "Content Generator": ["generated_content", "content_items", "content", "active_content"],
    "Content Calendar": ["content_calendar", "calendar", "calendar_df", "active_calendar"],
    "KPI Planner": ["kpi_plan", "active_kpi_plan", "kpis"],
}


def _find_session_artifact(candidates: list[str]) -> tuple[str | None, object]:
    for key in candidates:
        if key in st.session_state and st.session_state[key] is not None:
            val = st.session_state[key]
            if isinstance(val, (dict, list, str)) and len(val) == 0:
                continue
            return key, val
    return None, None


def _serialize_value(value: object) -> object:
    if hasattr(value, "to_dict"):
        try:
            return value.to_dict(orient="records")
        except TypeError:
            return value.to_dict()
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, list):
        return [_serialize_value(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _serialize_value(v) for k, v in value.items()}
    return str(value)


def _build_markdown_summary(bundle: dict, reviewed: bool) -> str:
    lines = [
        "# Campaign Review & Export Bundle",
        f"- **Generated (UTC):** {bundle['exported_at']}",
        f"- **Human Review Completed:** {'Yes' if reviewed else 'Pending'}",
        "",
        "## Stage Readiness",
    ]
    for stage, info in bundle["stages"].items():
        status = "Present" if info["present"] else "Missing"
        src = f" (`{info['source_key']}`)" if info["source_key"] else ""
        lines.append(f"- **{stage}:** {status}{src}")

    lines.append("")
    lines.append("## Stored Data Snapshot")
    for stage, info in bundle["stages"].items():
        lines.append(f"### {stage}")
        if not info["present"]:
            lines.append("_No data found in session state yet._")
        else:
            lines.append("```json")
            lines.append(json.dumps(info["data"], indent=2, default=str))
            lines.append("```")
        lines.append("")

    return "\n".join(lines)


def render_page() -> None:
    st.header("📦 Review & Export")
    st.caption(
        "Review campaign workflow artifacts, verify human sign-off, and export a package."
    )

    stages_payload: dict[str, dict] = {}
    present_count = 0

    for stage_label, keys in WORKFLOW_KEY_CANDIDATES.items():
        found_key, found_val = _find_session_artifact(keys)
        is_present = found_key is not None
        if is_present:
            present_count += 1
        stages_payload[stage_label] = {
            "present": is_present,
            "source_key": found_key,
            "data": _serialize_value(found_val) if is_present else None,
        }

    total_stages = len(WORKFLOW_KEY_CANDIDATES)
    m1, m2, m3 = st.columns(3)
    m1.metric("Workflow Stages Populated", f"{present_count} / {total_stages}")
    m2.metric("KPI Plan Ready", "Yes" if stages_payload["KPI Planner"]["present"] else "No")
    m3.metric("Export Format", "JSON + Markdown")

    st.divider()
    st.subheader("Stage Checklist")

    for stage_label, info in stages_payload.items():
        if info["present"]:
            st.success(f"**{stage_label}** — Loaded from `st.session_state['{info['source_key']}']`")
        else:
            st.warning(f"**{stage_label}** — Not yet in session state")

    st.divider()
    st.subheader("Human Review & Export")

    human_reviewed = st.checkbox(
        "I have reviewed the generated campaign assets, claims, and targets before export.",
        value=bool(st.session_state.get("review_approved", False)),
    )
    st.session_state["review_approved"] = human_reviewed

    if not human_reviewed:
        st.info("Human review is recommended/required before publishing or exporting final assets.")

    bundle = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "human_review_approved": human_reviewed,
        "stages": stages_payload,
    }

    json_str = json.dumps(bundle, indent=2, default=str)
    md_str = _build_markdown_summary(bundle, reviewed=human_reviewed)

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            label="Download Export Bundle (JSON)",
            data=json_str,
            file_name="campaign_review_export.json",
            mime="application/json",
            use_container_width=True,
        )
    with col_dl2:
        st.download_button(
            label="Download Review Summary (Markdown)",
            data=md_str,
            file_name="campaign_review_summary.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with st.expander("Inspect Export Payload (JSON)"):
        st.json(bundle)


if __name__ == "__main__":
    st.set_page_config(page_title="Review & Export", layout="wide")
    render_page()