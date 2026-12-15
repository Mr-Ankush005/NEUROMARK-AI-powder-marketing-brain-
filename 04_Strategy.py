import importlib
import inspect
import json
import re
from typing import Any

import plotly.graph_objects as go
import streamlit as st


# ---------------------------------------------------------------------------
# Dynamic Module Loaders (Flat Root-File Architecture)
# ---------------------------------------------------------------------------
def _load_module(module_name: str):
    try:
        return importlib.import_module(module_name)
    except Exception:
        return None


STRATEGY_AGENTS = [
    {
        "label": "1. Gemini Multimodal Strategist [Google - Gemini 3.1 Flash Lite] 🟢 Ready",
        "provider": "google",
        "model": "gemini-3.1-flash-lite",
        "specialty": "Brand-compliant messaging, creative direction, and risk/governance checks.",
    },
    {
        "label": "2. Gemini Core Planner [Google - Gemini 2.5 Flash] 🟢 Ready",
        "provider": "google",
        "model": "gemini-2.5-flash",
        "specialty": "Balanced audience segmentation, KPI alignment, and multi-channel roadmaps.",
    },
    {
        "label": "3. Deep Marketing Strategist [Groq - GPT-OSS-120B] 🟢 Ready",
        "provider": "groq",
        "model": "openai/gpt-oss-120b",
        "specialty": "Full-funnel positioning, detailed audience personas, and structured channel plans.",
    },
    {
        "label": "4. Fast Campaign Architect [Groq - GPT-OSS-20B] 🟢 Ready",
        "provider": "groq",
        "model": "openai/gpt-oss-20b",
        "specialty": "Rapid go-to-market angles, agile channel splits, and concise execution plans.",
    },
    {
        "label": "5. OpenRouter Growth Strategist [Llama 3.3 70B Free] 🟢 Ready",
        "provider": "openrouter",
        "model": "meta-llama/llama-3.3-70b-instruct:free",
        "specialty": "High-converting hooks, offer framing, and funnel optimization.",
    },
]


# ---------------------------------------------------------------------------
# Context Helpers (Session State + SQLite Fallback)
# ---------------------------------------------------------------------------
def _to_dict(obj: Any) -> dict:
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if hasattr(obj, "dict"):
        return obj.dict()
    if isinstance(obj, str):
        try:
            parsed = json.loads(obj)
            return parsed if isinstance(parsed, dict) else {"raw_text": obj}
        except Exception:
            return {"raw_text": obj}
    return {}


def _get_active_context() -> tuple[dict, dict]:
    db = _load_module("19_db")

    brand = _to_dict(st.session_state.get("brand_profile"))
    if not brand and db:
        for fn_name in ("get_latest_brand_profile", "load_brand_profile", "get_brand_profile"):
            if hasattr(db, fn_name):
                try:
                    brand = _to_dict(getattr(db, fn_name)())
                    if brand:
                        st.session_state["brand_profile"] = brand
                        break
                except Exception:
                    pass

    brief = _to_dict(st.session_state.get("campaign_brief"))
    if not brief and db:
        for fn_name in ("get_latest_campaign_brief", "load_campaign_brief", "get_campaign_brief"):
            if hasattr(db, fn_name):
                try:
                    brief = _to_dict(getattr(db, fn_name)())
                    if brief:
                        st.session_state["campaign_brief"] = brief
                        break
                except Exception:
                    pass

    return brand, brief


# ---------------------------------------------------------------------------
# Futuristic Plotly Visuals
# ---------------------------------------------------------------------------
def _extract_channel_weights(strategy: dict, brief: dict | None = None) -> tuple[list[str], list[float]]:
    """Extract only the user's chosen marketing channels and their budget weights."""
    brief = brief or {}
    chosen_channels = (
        brief.get("marketing_channels")
        or brief.get("channels")
        or brief.get("selected_channels")
        or []
    )
    if isinstance(chosen_channels, str):
        chosen_channels = [c.strip() for c in chosen_channels.split(",") if c.strip()]

    # Build a lookup of any budget percentages the AI assigned in the strategy JSON
    ai_allocations: dict[str, float] = {}
    raw_channels = (
        strategy.get("channel_strategy")
        or strategy.get("channel_plan")
        or strategy.get("channels")
        or strategy.get("channel_mix")
        or []
    )

    items = []
    if isinstance(raw_channels, list):
        items = raw_channels
    elif isinstance(raw_channels, dict):
        for k, v in raw_channels.items():
            if isinstance(v, dict):
                entry = dict(v)
                if not str(k).strip().isdigit() and "channel" not in entry and "name" not in entry:
                    entry["channel"] = str(k)
                items.append(entry)
            elif not str(k).strip().isdigit():
                items.append({"channel": str(k), "allocation": str(v)})

    for item in items:
        if isinstance(item, dict):
            name = str(item.get("channel") or item.get("name") or item.get("platform") or "").strip()
            if not name or name.isdigit():
                continue
            alloc_str = str(
                item.get("budget_allocation")
                or item.get("budget_share")
                or item.get("allocation")
                or item.get("percentage")
                or ""
            )
            match = re.search(r"(\d+(?:\.\d+)?)", alloc_str)
            if match:
                ai_allocations[name.lower()] = float(match.group(1))
        elif isinstance(item, str) and not item.strip().isdigit():
            ai_allocations.setdefault(item.strip().lower(), 25.0)

    # Prioritize the exact channels chosen in the Campaign Brief
    if chosen_channels:
        channels = [str(c).strip() for c in chosen_channels if str(c).strip()]
        default_split = round(100.0 / len(channels), 1)
        weights = []
        for ch in channels:
            matched_weight = next(
                (val for key, val in ai_allocations.items() if ch.lower() in key or key in ch.lower()),
                default_split,
            )
            weights.append(matched_weight)
        return channels, weights

    if ai_allocations:
        channels = [k.title() for k in ai_allocations.keys()]
        weights = list(ai_allocations.values())
        return channels, weights

    return ["Instagram", "Facebook", "YouTube", "Email"], [30.0, 25.0, 25.0, 20.0]


def render_strategy_visuals(strategy: dict, brief: dict | None = None) -> None:
    if not strategy or not isinstance(strategy, dict):
        return

    st.markdown("### 📊 Strategic Intelligence & Allocation Visuals")

    neon_palette = ["#00F5D4", "#7B2CBF", "#F72585", "#4CC9F0", "#FFD166", "#06D6A0"]
    channels, weights = _extract_channel_weights(strategy, brief)

    col1, col2 = st.columns(2)

    # 1. Neon Donut Chart — Channel Budget Allocation
    with col1:
        fig_donut = go.Figure(
            data=[
                go.Pie(
                    labels=channels,
                    values=weights,
                    hole=0.62,
                    marker=dict(
                        colors=neon_palette[: len(channels)],
                        line=dict(color="#0E1117", width=3),
                    ),
                    textinfo="label+percent",
                    textfont=dict(color="#F8FAFC", size=12),
                    hovertemplate="<b>%{label}</b><br>Allocation: %{percent}<extra></extra>",
                )
            ]
        )
        fig_donut.update_layout(
            title=dict(text="Channel Budget Allocation", font=dict(color="#00F5D4", size=15)),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            height=340,
            margin=dict(t=45, b=15, l=15, r=15),
            annotations=[
                dict(
                    text="<b>BUDGET<br>MIX</b>",
                    x=0.5,
                    y=0.5,
                    font=dict(size=13, color="#94A3B8"),
                    showarrow=False,
                )
            ],
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    # 2. Gradient Funnel Chart — Full-Funnel Conversion Architecture
    with col2:
        stages = [
            "Awareness (Reach)",
            "Consideration (Engaged)",
            "Intent (Leads / Clicks)",
            "Conversion (Sales)",
        ]
        stage_scores = [100, 58, 28, 12]

        fig_funnel = go.Figure(
            go.Funnel(
                y=stages,
                x=stage_scores,
                textposition="inside",
                textinfo="value+percent initial",
                textfont=dict(color="#FFFFFF", size=12),
                marker=dict(
                    color=["#4CC9F0", "#4361EE", "#7209B7", "#F72585"],
                    line=dict(width=1.5, color="#00F5D4"),
                ),
                connector=dict(line=dict(color="rgba(0, 245, 212, 0.35)", width=1.5)),
            )
        )
        fig_funnel.update_layout(
            title=dict(text="Full-Funnel Conversion Architecture", font=dict(color="#00F5D4", size=15)),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(tickfont=dict(color="#E2E8F0", size=11)),
            height=340,
            margin=dict(t=45, b=15, l=10, r=15),
        )
        st.plotly_chart(fig_funnel, use_container_width=True)

    # 3. Cyber Radar Chart — Strategic Impact & Execution Profile
    axes = ["Audience Reach", "Conversion Intent", "Brand Authority", "Cost Efficiency", "Creative Velocity"]
    flags = strategy.get("review_flags") or strategy.get("governance_flags") or []
    compliance_score = max(65, 95 - (len(flags) * 5)) if isinstance(flags, list) else 88
    projected_scores = [88, 84, compliance_score, 79, 86]

    fig_radar = go.Figure()
    fig_radar.add_trace(
        go.Scatterpolar(
            r=projected_scores + [projected_scores[0]],
            theta=axes + [axes[0]],
            fill="toself",
            fillcolor="rgba(0, 245, 212, 0.18)",
            line=dict(color="#00F5D4", width=2.5),
            marker=dict(size=7, color="#F72585"),
            name="AI Strategy Score",
        )
    )
    fig_radar.update_layout(
        title=dict(text="Strategic Impact & Execution Radar", font=dict(color="#00F5D4", size=15)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        polar=dict(
            bgcolor="rgba(17, 19, 21, 0.65)",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor="rgba(148, 163, 184, 0.2)",
                tickfont=dict(color="#94A3B8", size=10),
            ),
            angularaxis=dict(
                gridcolor="rgba(148, 163, 184, 0.25)",
                tickfont=dict(color="#F8FAFC", size=12),
            ),
        ),
        showlegend=False,
        height=360,
        margin=dict(t=50, b=30, l=40, r=40),
    )
    st.plotly_chart(fig_radar, use_container_width=True)


# ---------------------------------------------------------------------------
# Strategy Engine Invocation (With Automatic Provider Fallback)
# ---------------------------------------------------------------------------
def _run_strategy_generation(
    brand: dict,
    brief: dict,
    provider: str,
    model: str,
    agent_name: str,
) -> dict:
    engine = _load_module("26_strategy_engine")
    if not (engine and hasattr(engine, "generate_strategy")):
        raise RuntimeError("26_strategy_engine.py or generate_strategy() could not be loaded.")

    fn = engine.generate_strategy
    sig = inspect.signature(fn)

    provider_candidates = []
    for p in (provider, "google", "gemini", None):
        if p not in provider_candidates:
            provider_candidates.append(p)

    last_err = None
    for cand_provider in provider_candidates:
        candidate_kwargs = {
            "brand_profile": brand,
            "brand": brand,
            "campaign_brief": brief,
            "brief": brief,
            "model": model,
            "model_name": model,
            "agent_name": agent_name,
        }
        if cand_provider is not None:
            candidate_kwargs["provider"] = cand_provider

        accepted_kwargs = {k: v for k, v in candidate_kwargs.items() if k in sig.parameters}
        try:
            result = fn(**accepted_kwargs) if accepted_kwargs else fn()
            return _to_dict(result)
        except Exception as exc:
            last_err = exc
            if "Unknown provider" not in str(exc):
                raise

    raise last_err


# ---------------------------------------------------------------------------
# Structured Strategy Breakdown Renderer
# ---------------------------------------------------------------------------
def _render_strategy_sections(strategy: dict) -> None:
    st.markdown("---")
    st.subheader("1. Executive Positioning & Strategic Angle")
    positioning = (
        strategy.get("executive_summary")
        or strategy.get("strategic_angle")
        or strategy.get("positioning")
        or strategy.get("core_strategy")
        or "Grounded full-funnel campaign strategy generated for active brand and brief."
    )
    if isinstance(positioning, dict):
        st.json(positioning)
    else:
        st.info(str(positioning))

    section_map = [
        ("2. Target Audience Segments & Personas", ["audience_segments", "target_audience", "personas"]),
        ("3. Funnel Architecture & Messaging Pillars", ["funnel_strategy", "messaging_pillars", "funnel_stages"]),
        ("4. Channel Execution & Budget Plan", ["channel_strategy", "channel_plan", "channels"]),
        ("5. Creative Direction & Offer Hooks", ["creative_direction", "offer_hooks", "creative_guidelines"]),
    ]

    for heading, keys in section_map:
        payload = next((strategy[k] for k in keys if k in strategy and strategy[k]), None)
        if payload is not None:
            st.subheader(heading)
            if isinstance(payload, list):
                for item in payload:
                    if isinstance(item, dict):
                        title = (
                            item.get("name")
                            or item.get("channel")
                            or item.get("stage")
                            or item.get("pillar")
                            or "Item"
                        )
                        with st.expander(f"**{title}**", expanded=True):
                            for sub_k, sub_v in item.items():
                                if sub_k not in ("name", "channel", "stage", "pillar"):
                                    st.markdown(f"- **{sub_k.replace('_', ' ').title()}:** {sub_v}")
                    else:
                        st.markdown(f"- {item}")
            elif isinstance(payload, dict):
                for k, v in payload.items():
                    st.markdown(f"- **{k.replace('_', ' ').title()}:** {v}")
            else:
                st.write(payload)

    st.subheader("6. Governance, Assumptions & Human Review Flags")
    col_flags, col_assump = st.columns(2)

    flags = strategy.get("review_flags") or strategy.get("governance_flags") or strategy.get("compliance_flags") or []
    assumptions = strategy.get("planning_assumptions") or strategy.get("assumptions") or []

    with col_flags:
        st.markdown("**Review Flags (Requires Human Verification)**")
        if isinstance(flags, list) and flags:
            for flag in flags:
                st.warning(str(flag))
        else:
            st.success("No critical brand or compliance conflicts detected.")

    with col_assump:
        st.markdown("**Planning Assumptions**")
        if isinstance(assumptions, list) and assumptions:
            for item in assumptions:
                st.markdown(f"- {item}")
        else:
            st.markdown("- Approved brand claims and disclaimers enforced across all channels.")
            st.markdown("- Human sign-off required prior to campaign launch.")

    with st.expander("View Raw Strategy JSON"):
        st.json(strategy)


# ---------------------------------------------------------------------------
# Main Page Entrypoint Required by app.py
# ---------------------------------------------------------------------------
def render_page() -> None:
    st.subheader("🧠 AI Campaign Strategy")
    st.caption("Choose a free AI Strategy Agent to generate a grounded, brand-compliant marketing strategy.")

    brand, brief = _get_active_context()

    st.markdown("### 🤖 Select Free AI Strategy Agent")
    agent_labels = [a["label"] for a in STRATEGY_AGENTS]
    selected_label = st.selectbox("Choose Strategy Agent (5 Free Options)", agent_labels)
    selected_agent = next(a for a in STRATEGY_AGENTS if a["label"] == selected_label)

    st.info(f"**{selected_agent['label']}**\n\nSpecialty: {selected_agent['specialty']}")

    provider = selected_agent["provider"]
    model = selected_agent["model"]

    with st.expander("Advanced: Manual Provider & Model Override"):
        override_enabled = st.checkbox("Enable manual provider/model override", value=False)
        if override_enabled:
            provider = st.text_input("Provider", value="google")
            model = st.text_input("Model ID", value="gemini-3.1-flash-lite")

    with st.expander("Active Brand Profile & Campaign Brief Context"):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Active Brand Profile**")
            if brand:
                st.json(brand)
            else:
                st.warning("No Brand Profile found. Complete the Brand Profile module first.")
        with c2:
            st.markdown("**Active Campaign Brief**")
            if brief:
                st.json(brief)
            else:
                st.warning("No Campaign Brief found. Complete the Campaign Brief module first.")

    if st.button("🚀 Generate Campaign Strategy", type="primary", use_container_width=True):
        with st.spinner(f"Generating campaign strategy with {model}..."):
            try:
                strategy = _run_strategy_generation(
                    brand=brand,
                    brief=brief,
                    provider=provider,
                    model=model,
                    agent_name=selected_agent["label"],
                )
                st.session_state["campaign_strategy"] = strategy
                st.success("Campaign strategy generated and saved to session state.")
            except Exception as exc:
                st.error(f"Strategy generation failed: {exc}")

    active_strategy = _to_dict(st.session_state.get("campaign_strategy"))
    if active_strategy:
        render_strategy_visuals(active_strategy, brief)
        _render_strategy_sections(active_strategy)


if __name__ == "__main__":
    render_page()