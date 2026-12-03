import uuid
from datetime import datetime
import streamlit as st


def reset_session() -> None:
    st.session_state["messages"] = []
    st.session_state["thread_id"] = str(uuid.uuid4())
    st.session_state["material_loaded"] = False
    st.session_state["material_names"] = []


def _first_user_title(messages: list[dict]) -> str:
    for m in messages:
        if m["role"] == "user":
            content = m.get("content")
            if isinstance(content, str) and content.strip():
                return content
            if m.get("images"):
                return "📷 Screenshot question"
    return "No title"


def save_current_chat() -> None:
    if not st.session_state.get("messages"):
        return
    st.session_state.setdefault("chat_history", [])
    title_source = _first_user_title(st.session_state["messages"])
    title = title_source[:50] + "..." if len(title_source) > 50 else title_source
    summary = {
        "id": st.session_state["thread_id"],
        "title": title,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "messages": st.session_state["messages"].copy(),
    }
    if not any(c["id"] == summary["id"] for c in st.session_state["chat_history"]):
        st.session_state["chat_history"].append(summary)


def load_chat(chat_id: str) -> bool:
    for chat in st.session_state.get("chat_history", []):
        if chat["id"] == chat_id:
            save_current_chat()
            st.session_state["messages"] = chat["messages"].copy()
            st.session_state["thread_id"] = chat["id"]
            return True
    return False