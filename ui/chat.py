import streamlit as st
import html
from config import MAX_IMAGES_PER_MESSAGE

def _render_image_grid(images: list) -> None:
    n = min(len(images), MAX_IMAGES_PER_MESSAGE)
    cols = st.columns(n)
    for i, img in enumerate(images[:n]):
        with cols[i % n]:
            st.image(img, use_container_width=True)

def render_bubble(role: str, content: str, images: list = None):
    if role == "user":
        emoji = "🌸"
        bubble_class = "user-bubble"
        row_class = "row-right"
    else:
        emoji = "✨"
        bubble_class = "assistant-bubble"
        row_class = "row-left"

    safe_content = html.escape(content).replace("\n", "<br>")

    if images:
        _render_image_grid(images)

    st.markdown(
        f"""
        <div class="chat-row {row_class}">
            <div class="avatar">{emoji}</div>
            <div class="{bubble_class}">
                {safe_content}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_messages() -> None:
    for message in st.session_state["messages"]:
        render_bubble(
            role=message["role"],
            content=message.get("content", ""),
            images=message.get("images")
        )