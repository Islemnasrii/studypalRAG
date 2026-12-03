import streamlit as st
from config import APP_TITLE, APP_ICON
from session import reset_session, load_chat
from rag import build_vectorstore, load_vectorstore
from config import VECTORSTORE_DIR


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(f"## {APP_ICON} {APP_TITLE}")
        st.markdown("### 📖 Course material")
        uploaded = st.file_uploader(
            "Upload PDFs or .txt notes",
            type=["pdf", "txt"],
            accept_multiple_files=True,
            key="material_uploader",
        )
        if uploaded and st.button("📥 Index this material", use_container_width=True):
            with st.spinner("Chunking & embedding…"):
                try:
                    build_vectorstore(uploaded)
                    st.session_state["material_loaded"] = True
                    st.session_state["material_names"] = [f.name for f in uploaded]
                    st.success(f"Indexed {len(uploaded)} file(s).")
                except ValueError as ve:
                    st.error(f"⚠️ {str(ve)}")
                except Exception as e:
                    st.error(f"❌ Indexing failed: {e}")

        if st.session_state.get("material_loaded"):
            names = ", ".join(st.session_state.get("material_names", []))
            st.caption(f"✅ Loaded: {names}")
            if st.button("🗑️ Clear material", use_container_width=True):
                import shutil, os
                if os.path.exists(VECTORSTORE_DIR):
                    shutil.rmtree(VECTORSTORE_DIR)
                st.session_state["material_loaded"] = False
                st.session_state["material_names"] = []
                st.rerun()
        st.divider()
        st.markdown("### 💬 Chats")
        if st.button("➕ New chat", use_container_width=True):
            save_and_reset()

        for chat in reversed(st.session_state.get("chat_history", [])):
            if st.button(f"{chat['title']}\n_{chat['date']}_", key=chat["id"], use_container_width=True):
                load_chat(chat["id"])
                st.rerun()


def save_and_reset():
    from session import save_current_chat
    save_current_chat()
    reset_session()
    st.rerun()