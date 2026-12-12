
import importlib.util
import json
import streamlit as st

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BACKEND_PATH = BASE_DIR / "13_content_generator.py"


def load_backend():
    if not BACKEND_PATH.exists():
        raise FileNotFoundError(
            "13_content_generator.py was not found."
        )

    spec = importlib.util.spec_from_file_location(
        "content_generator_backend",
        str(BACKEND_PATH)
    )

    if spec is None or spec.loader is None:
        raise ImportError("Unable to load content generator backend.")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


def render_generated_content(content, prefix="generated"):
    st.subheader("Generated Marketing Content")

    fields = [
        ("headline", "Headline"),
        ("primary_text", "Primary Text"),
        ("caption", "Caption"),
        ("subject_line", "Subject Line"),
        ("preview_text", "Preview Text"),
        ("email_body", "Email Body"),
        ("call_to_action", "Call to Action"),
        ("creative_direction", "Creative Direction"),
        ("compliance_notes", "Compliance Notes"),
    ]

    for key, label in fields:
        value = content.get(key)

        if value:
            st.markdown(f"**{label}**")
            st.text_area(
                label,
                value=str(value),
                height=120,
                key=f"{prefix}_{key}",
            )

    hashtags = content.get("hashtags", [])

    if hashtags:
        st.markdown("**Hashtags**")
        st.write(" ".join(
            tag if str(tag).startswith("#") else f"#{tag}"
            for tag in hashtags
        ))

    st.warning(
        "Human review is required before using or publishing this content."
    )

    st.download_button(
        label="Download Generated Content",
        data=json.dumps(content, ensure_ascii=False, indent=4, default=str),
        file_name="generated_marketing_content.json",
        mime="application/json",
        use_container_width=True,
        key=f"{prefix}_download",
    )


def render_saved_content_history(backend):
    st.divider()
    st.header("📚 Saved Content History")

    try:
        db = backend.load_module(
            "19_db.py",
            "content_history_database"
        )

        saved_contents = db.get_generated_contents(limit=100)

    except Exception as error:
        st.error(f"Unable to load saved content: {error}")
        return

    if not saved_contents:
        st.info(
            "No saved content found yet. Generate your first "
            "marketing draft to see it here."
        )
        return

    st.success(f"{len(saved_contents)} saved content record(s) found.")

    st.markdown("### Previously Generated Drafts")

    for item in saved_contents:
        with st.expander(
            f"#{item['id']} | {item['campaign_name']} | "
            f"{item['channel']} | {item['content_format']}"
        ):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**Campaign**")
                st.write(item["campaign_name"])

                st.markdown("**Channel**")
                st.write(item["channel"])

            with col2:
                st.markdown("**Format**")
                st.write(item["content_format"])

                st.markdown("**Status**")
                st.write(item["status"])

            st.caption(f"Created: {item['created_at']}")

    st.divider()
    st.markdown("### View a Saved Draft")

    selected_id = st.selectbox(
        "Select a saved content draft",
        options=[item["id"] for item in saved_contents],
        format_func=lambda content_id: next(
            (
                f"#{item['id']} - {item['campaign_name']} "
                f"({item['channel']} - {item['content_format']})"
                for item in saved_contents
                if item["id"] == content_id
            ),
            f"Draft #{content_id}"
        ),
        key="saved_content_selection",
    )

    if selected_id is not None:
        try:
            selected_content = db.get_generated_content(selected_id)

            if selected_content:
                st.subheader(
                    f"Saved Draft #{selected_content['id']}"
                )

                st.write(
                    f"**Status:** {selected_content['status']}"
                )

                render_generated_content(
                    selected_content["content_data"],
                    prefix=f"saved_{selected_id}",
                )
            else:
                st.warning("Selected draft could not be found.")

        except Exception as error:
            st.error(f"Unable to open saved draft: {error}")


def render_page():

    st.title("✍️ AI Content Generator")

    st.caption(
        "Generate channel-specific marketing content using your "
        "approved campaign strategy and brand profile."
    )

    try:
        backend = load_backend()

    except Exception as error:
        st.error(f"Unable to load content generator: {error}")
        return

    # Saved content history is independent of session state.
    render_saved_content_history(backend)

    st.divider()
    st.header("✨ Create New Marketing Content")

    try:
        campaign_data = backend.get_campaign_inputs()

    except Exception as error:
        st.error(f"Unable to load campaign information: {error}")
        return

    strategy = st.session_state.get("generated_strategy")
    strategy_approved = st.session_state.get(
        "strategy_approved", False
    )

    if not strategy:
        st.warning(
            "No campaign strategy found. Generate a strategy "
            "in the Campaign Strategy module first."
        )
        return

    if not strategy_approved:
        st.warning(
            "Your campaign strategy has not been approved yet."
        )
        st.info(
            "Go to Campaign Strategy and approve the generated strategy "
            "before creating content."
        )
        return

    try:
        backend.validate_strategy(strategy)

    except Exception as error:
        st.error(f"Invalid campaign strategy: {error}")
        return

    brand = campaign_data.get("brand_profile", {})
    brief = campaign_data.get("campaign_brief", {})

    st.success("Approved campaign strategy detected.")

    with st.expander("Campaign Information", expanded=True):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Brand**")
            st.write(
                brand.get("brand_name")
                or brand.get("name")
                or "Configured Brand"
            )

            st.markdown("**Campaign**")
            st.write(
                brief.get("campaign_name")
                or brief.get("campaign_objective")
                or "Current Campaign"
            )

        with col2:
            st.markdown("**Campaign Channels**")
            channels = backend.get_available_channels(brief)

            if channels:
                st.write(", ".join(channels))
            else:
                st.warning("No campaign channels found.")

    if not channels:
        st.error(
            "No channels are available in the campaign brief. "
            "Update your Campaign Brief first."
        )
        return

    st.divider()
    st.subheader("Content Configuration")

    with st.form("content_generation_form"):

        selected_channel = st.selectbox(
            "Select Marketing Channel",
            channels,
        )

        content_formats = [
            "Social Media Post",
            "Advertisement Copy",
            "Email Marketing",
            "Product Description",
            "Blog Introduction",
        ]

        selected_format = st.selectbox(
            "Select Content Format",
            content_formats,
        )

        tone_override = st.selectbox(
            "Content Tone",
            [
                "Use Brand Default",
                "Professional",
                "Friendly",
                "Persuasive",
                "Informative",
                "Creative",
            ],
        )

        additional_instructions = st.text_area(
            "Additional Instructions (Optional)",
            placeholder=(
                "Example: Focus on product benefits and use "
                "a clear call to action."
            ),
            height=100,
        )

        generate_button = st.form_submit_button(
            "✨ Generate Marketing Content",
            use_container_width=True,
        )

    if generate_button:

        final_tone = (
            ""
            if tone_override == "Use Brand Default"
            else tone_override
        )

        with st.spinner(
            "Generating your marketing content with Groq..."
        ):
            try:
                generated_content = backend.generate_content(
                    strategy=strategy,
                    channel=selected_channel,
                    content_format=selected_format,
                    tone_override=final_tone,
                    additional_instructions=additional_instructions,
                )

                st.session_state["generated_content"] = generated_content
                st.session_state["content_generation_error"] = None

                st.success(
                    "Content generated and saved successfully!"
                )

            except Exception as error:
                st.session_state["content_generation_error"] = str(error)

    generation_error = st.session_state.get(
        "content_generation_error"
    )

    if generation_error:
        st.error(
            "Content generation failed. Please try again."
        )
        st.code(generation_error)

    generated_content = st.session_state.get(
        "generated_content"
    )

    if generated_content:
        st.divider()
        render_generated_content(
            generated_content,
            prefix="current_generated",
        )
