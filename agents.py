import streamlit as st
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

from config import TEXT_MODEL_NAME, VISION_MODEL_NAME


@st.cache_resource
def get_memory() -> MemorySaver:
    return MemorySaver()


@st.cache_resource
def get_text_agent():
    model = ChatOllama(model=TEXT_MODEL_NAME, temperature=0.2) 
    return create_agent(
        model=model,
        tools=[],
        name="tutor_agent",
        checkpointer=get_memory(),
    )


@st.cache_resource
def get_vision_model() -> ChatOllama:
    return ChatOllama(model=VISION_MODEL_NAME, temperature=0)


@st.cache_resource
def get_vectorstore():
    from rag import load_vectorstore
    return load_vectorstore()