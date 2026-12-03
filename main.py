import html
from typing import Any
import streamlit as st

from config import APP_TITLE, APP_ICON, SUPPORTED_IMAGE_TYPES
from prompts import build_tutor_messages, build_quiz_messages
from session import reset_session, save_current_chat
from agents import get_text_agent, get_vision_model, get_vectorstore
from vision import describe_image
from rag import retrieve_context
from ui.sidebar import render_sidebar
from ui.chat import render_messages, render_bubble, _render_image_grid
from ui.styles import inject_custom_css


st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

if "messages" not in st.session_state:
    reset_session()

inject_custom_css()
render_sidebar()

chat_input = st.chat_input(
    "Ask a question about your course material, or attach a screenshot…",
    accept_file="multiple",
    file_type=SUPPORTED_IMAGE_TYPES,
)
if len(st.session_state["messages"]) == 0 and not chat_input:
    st.markdown(
        """
        <div class="hero-wrap">
            <div class="hero-title">How can I help you revise today?</div>
            <div class="hero-sub">Upload your course PDF in the sidebar, then ask me anything.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

render_messages()

question = None
uploaded_images = []
has_images = False

if chat_input:
    question = chat_input.text
    uploaded_images = chat_input.files
    has_images = bool(uploaded_images)

if question:
    user_message: dict[str, Any] = {"role": "user", "content": question}
    if has_images:
        user_message["images"] = [img.getvalue() for img in uploaded_images]
    st.session_state["messages"].append(user_message)

    render_bubble("user", question, uploaded_images if has_images else None)

    config = {"configurable": {"thread_id": st.session_state["thread_id"]}}
    agent = get_text_agent()
    vectordb = get_vectorstore()

    placeholder = st.empty()

    placeholder.markdown(
        '<div class="chat-row row-left"><div class="avatar">✨</div><div class="assistant-bubble">▌</div></div>', 
        unsafe_allow_html=True
    )
    full_response = ""

    try:
        combined_question = question
        if has_images:
            placeholder.markdown(
                '<div class="chat-row row-left"><div class="avatar">✨</div><div class="assistant-bubble">🔎 Reading your image…</div></div>', 
                unsafe_allow_html=True
            )
            img_desc = describe_image(get_vision_model(), question, uploaded_images)
            combined_question = f"{question}\n\n[What I can see: {img_desc}]"

        context, citations = retrieve_context(vectordb, combined_question)
        history = st.session_state["messages"][:-1]
        messages = build_tutor_messages(combined_question, context, citations, history)

        for chunk in agent.stream({"messages": messages}, config=config, stream_mode="messages"):
            msg_chunk = chunk[0] if isinstance(chunk, tuple) else chunk
            token = getattr(msg_chunk, "content", "") or ""
            if token:
                full_response += token
                
                safe_text = html.escape(full_response).replace("\n", "<br>")
                placeholder.markdown(
                    f'<div class="chat-row row-left"><div class="avatar">✨</div><div class="assistant-bubble">{safe_text}<span class="streaming-cursor"></span></div></div>', 
                    unsafe_allow_html=True
                )
        safe_text = html.escape(full_response).replace("\n", "<br>")
        placeholder.markdown(
            f'<div class="chat-row row-left"><div class="avatar">✨</div><div class="assistant-bubble">{safe_text}</div></div>', 
            unsafe_allow_html=True
        )

    except Exception as e:
        full_response = f"⚠️ Error: `{e}`"
        placeholder.markdown(
            f'<div class="chat-row row-left"><div class="avatar">✨</div><div class="assistant-bubble">{full_response}</div></div>', 
            unsafe_allow_html=True
        )

    st.session_state["messages"].append({"role": "assistant", "content": full_response})
    st.rerun()