import importlib.util
import json
from pathlib import Path
from typing import Any, Dict

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent


def load_strategy_engine() -> Any:
    """Dynamically load 26_strategy_engine.py."""
    engine_path = BASE_DIR / "26_strategy_engine.py"
    if not engine_path.exists():
        raise FileNotFoundError(f"Strategy engine not found at {engine_path}")
    spec = importlib.util.spec_from_file_location("strategy_engine", str(engine_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load module spec from {engine_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_ai_client() -> Any:
    """Dynamically load 10_ai_client.py."""
    client_path = BASE_DIR / "10_ai_client.py"
    if not client_path.exists():
        raise FileNotFoundError(f"AI client not found at {client_path}")
    spec = importlib.util.spec_from_file_location("ai_client", str(client_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load module spec from {client_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _render_strategy_sections(strategy: Dict[str, Any]) -> None:
    """Render all structured strategy sections cleanly in Streamlit."""
    meta = strategy.get("_meta", {})
    if meta:
        st.caption(
            f"Brand: **{meta.get('brand_name', 'N/A')}** | "
            f"Campaign: **{meta.get('campaign_name', 'N/A')}** | "
            f"Agent: **{meta.get('agent_name', 'N/A')}** | "
            f"Model: `{meta.get('model_used', 'N/A')}`"
        )

    # 1. Core Strategy Overview
    st.subheader("1. Strategic Overview")
    st.markdown(f"**Campaign Summary:** {strategy.get('campaign_summary', '')}")
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"**Campaign Positioning**\n\n{strategy.get('campaign_positioning', '')}")
    with col2:
        st.info(f"**Strategic Approach**\n\n{strategy.get('strategic_approach', '')}")

    st.divider()

    # 2. Audience Segments & Personas
    st.subheader("2. Target Audience Segments")
    segments = strategy.get("audience_segments", [])
    if segments:
        for idx, seg in enumerate(segments, start=1):
            with st.expander(
                f"Segment {idx}: {seg.get('segment_name', 'Audience Segment')}",
                expanded=True,
            ):
                st.write(seg.get("audience_description", ""))
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown("**Needs**")
                    for item in seg.get("audience_needs", []):
                        st.markdown(f"- {item}")
                with c2:
                    st.markdown("**Pain Points**")
                    for item in seg.get("audience_pain_points", []):
                        st.markdown(f"- {item}")
                with c3:
                    st.markdown("**Motivations**")
                    for item in seg.get("audience_motivations", []):
                        st.markdown(f"- {item}")
    else:
        st.write("No audience segments returned.")

    st.divider()

    # 3. Messaging Architecture
    st.subheader("3. Messaging Architecture")
    st.success(f"**Core Key Message:** {strategy.get('key_message', '')}")
    m1, m2 = st.columns(2)
    with m1:
        st.markdown("**Messaging Angles**")
        for angle in strategy.get("messaging_angles", []):
            st.markdown(f"- {angle}")
    with m2:
        st.markdown("**Supporting Messages**")
        for msg in strategy.get("supporting_messages", []):
            st.markdown(f"- {msg}")

    st.divider()

    # 4. Channel Strategy
    st.subheader("4. Channel Strategy & Content Direction")
    channels = strategy.get("channel_strategy", [])
    if channels:
        for ch in channels:
            with st.container(border=True):
                st.markdown(f"#### {ch.get('channel', 'Channel')}")
                st.markdown(f"**Rationale:** {ch.get('channel_rationale', '')}")
                st.markdown(f"**Content Direction:** {ch.get('content_direction', '')}")
    else:
        st.write("No channel strategy details returned.")

    st.divider()

    # 5. Execution & KPIs
    st.subheader("5. Execution Recommendations & Success Metrics")
    e1, e2 = st.columns(2)
    with e1:
        st.markdown("**Execution Recommendations**")
        for rec in strategy.get("execution_recommendations", []):
            st.markdown(f"- {rec}")
    with e2:
        st.markdown("**Success Metrics (KPIs)**")
        for metric in strategy.get("success_metrics", []):
            st.markdown(f"- {metric}")

    st.divider()

    # 6. Governance, Assumptions & Human Review Flags
    st.subheader("6. Governance, Assumptions & Human Review Flags")
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Review Flags (Requires Human Verification)**")
        flags = strategy.get("review_flags", [])
        if flags:
            for flag in flags:
                st.warning(flag)
        else:
            st.write("No review flags raised.")
    with g2:
        st.markdown("**Planning Assumptions**")
        for assumption in strategy.get("assumptions", []):
            st.markdown(f"- {assumption}")

    # 7. Human Approval Gate & Raw JSON Export
    st.divider()
    st.subheader("7. Human Review & Approval")
    approved = st.checkbox(
        "I have reviewed the strategy, compliance flags, and disclaimers, and approve this strategy for downstream content generation.",
        value=st.session_state.get("strategy_approved", False),
        key="strategy_approval_checkbox",
    )
    st.session_state["strategy_approved"] = approved

    if approved:
        st.success("Strategy approved for downstream modules (Content Generator, Calendar & KPI Planner).")
    else:
        st.info("Pending human approval. Review all flags before moving to Set 4.")

    with st.expander("View / Download Structured Strategy JSON"):
        clean_json = {k: v for k, v in strategy.items() if k != "_meta"}
        json_str = json.dumps(clean_json, indent=2, ensure_ascii=False)
        st.download_button(
            label="Download Strategy JSON",
            data=json_str,
            file_name="campaign_strategy.json",
            mime="application/json",
        )
        st.json(clean_json)


def render_page() -> None:
    """Main entry point called by app.py."""
    st.header("🧠 AI Campaign Strategy")
    st.caption(
        "Choose a free AI Strategy Agent to generate a grounded, brand-compliant marketing strategy."
    )

    try:
        engine = load_strategy_engine()
        ai_client_module = load_ai_client()
    except Exception as exc:
        st.error(f"Failed to load modules: {exc}")
        return

    try:
        all_briefs = engine.get_all_briefs()
        inputs = engine.get_campaign_inputs(
            selected_brief=all_briefs[-1] if all_briefs else None
        )
    except ValueError as val_err:
        st.warning(str(val_err))
        st.info("Complete **Brand Profile** (Set 2A) and **Campaign Brief** (Set 2B) in the sidebar first.")
        return
    except Exception as exc:
        st.error(f"Database error while loading inputs: {exc}")
        return

    brand = inputs["brand_profile"]

    selected_brief = inputs["campaign_brief"]
    if len(all_briefs) > 1:
        brief_labels = [
            f"#{i + 1}: {b.get('campaign_name', 'Unnamed Campaign')} ({b.get('objective', 'No objective')})"
            for i, b in enumerate(all_briefs)
        ]
        chosen_idx = st.selectbox(
            "Select Saved Campaign Brief",
            options=list(range(len(all_briefs))),
            index=len(all_briefs) - 1,
            format_func=lambda i: brief_labels[i],
        )
        selected_brief = all_briefs[chosen_idx]

    # ============================================================
    # 5 Free AI Strategy Agents Selector
    # ============================================================
    st.divider()
    st.subheader("🤖 Select Free AI Strategy Agent")

    strategy_agents = ai_client_module.get_strategy_agents_for_ui()
    provider_options = ai_client_module.get_provider_options_for_ui()
    configured_providers = [name for name, info in provider_options.items() if info["enabled"]]

    if not configured_providers:
        st.error(
            "No AI API key detected in `.env`. Add `GROQ_API_KEY` (unlocks Agents 1–3 immediately) "
            "or `GEMINI_API_KEY` / `OPENROUTER_API_KEY` in your project `.env` file."
        )
        st.stop()

    saved_provider = None
    saved_model = None
    if selected_brief and selected_brief.get("id"):
        saved_config = ai_client_module.get_campaign_ai_config(selected_brief["id"])
        if saved_config:
            saved_provider = saved_config.get("provider")
            saved_model = saved_config.get("model")

    default_agent_idx = 0
    for idx, ag in enumerate(strategy_agents):
        if saved_provider and saved_model and ag["provider"] == saved_provider and ag["model"] == saved_model:
            default_agent_idx = idx
            break
    else:
        for idx, ag in enumerate(strategy_agents):
            if ag["enabled"]:
                default_agent_idx = idx
                break

    selected_agent_idx = st.selectbox(
        "Choose Strategy Agent (5 Free Options)",
        options=list(range(len(strategy_agents))),
        index=default_agent_idx,
        format_func=lambda i: strategy_agents[i]["status_label"],
    )
    chosen_agent = strategy_agents[selected_agent_idx]

    selected_provider = chosen_agent["provider"]
    selected_model = chosen_agent["model"]
    selected_agent_name = chosen_agent["name"]
    is_agent_enabled = chosen_agent["enabled"]

    st.info(
        f"**{chosen_agent['name']}** (`{chosen_agent['badge']}`)\n\n"
        f"**Specialty:** {chosen_agent['specialty']}"
    )

    if not is_agent_enabled:
        st.warning(
            f"This agent requires `{chosen_agent['env_key']}` in your `.env` file. "
            f"Agents 1–3 work automatically with `GROQ_API_KEY`."
        )

    with st.expander("Advanced: Manual Provider & Model Override", expanded=False):
        use_manual = st.checkbox("Override agent preset with manual provider/model", value=False)
        if use_manual:
            c1, c2 = st.columns(2)
            with c1:
                prov_names = list(provider_options.keys())
                manual_provider = st.selectbox(
                    "Provider",
                    options=prov_names,
                    index=prov_names.index(selected_provider),
                    format_func=lambda p: f"{p} {'✅' if provider_options[p]['enabled'] else '🔑'}",
                )
            with c2:
                avail_models = provider_options[manual_provider]["models"]
                manual_model = st.selectbox("Model", options=avail_models)

            selected_provider = manual_provider
            selected_model = manual_model
            selected_agent_name = f"Custom ({manual_provider} · {manual_model})"
            is_agent_enabled = provider_options[manual_provider]["enabled"]

    with st.expander("Active Brand Profile & Campaign Brief Context", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**Brand Name:** {brand.get('brand_name', 'N/A')}")
            st.markdown(f"**Industry:** {brand.get('industry', 'N/A')}")
            st.markdown(f"**Tone:** {brand.get('brand_tone', 'N/A')}")
            st.markdown(f"**Prohibited Phrases:** {brand.get('prohibited_phrases', 'None')}")
        with c2:
            st.markdown(f"**Campaign Name:** {selected_brief.get('campaign_name', 'N/A')}")
            st.markdown(f"**Objective:** {selected_brief.get('objective', 'N/A')}")
            st.markdown(f"**Channels:** {selected_brief.get('channels', 'N/A')}")
            st.markdown(f"**Budget Range:** {selected_brief.get('budget_range', 'N/A')}")

    if st.button("✨ Generate Campaign Strategy", type="primary", use_container_width=True):
        if not is_agent_enabled:
            st.error(
                f"Cannot generate: `{provider_options[selected_provider]['env_key']}` is missing in `.env`."
            )
        else:
            with st.spinner(f"Generating structured strategy with {selected_agent_name}..."):
                try:
                    generated = engine.generate_strategy(
                        selected_brief=selected_brief,
                        provider=selected_provider,
                        model=selected_model,
                        agent_name=selected_agent_name,
                    )
                    st.session_state["generated_strategy"] = generated
                    st.session_state["strategy_approved"] = False
                    st.success(f"Campaign strategy generated successfully using {selected_agent_name}!")
                except Exception as exc:
                    st.error(f"Strategy generation failed: {exc}")

    if "generated_strategy" in st.session_state and st.session_state["generated_strategy"]:
        st.divider()
        _render_strategy_sections(st.session_state["generated_strategy"])


if __name__ == "__main__":
    render_page()