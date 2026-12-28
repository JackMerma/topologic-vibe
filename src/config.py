# General
import streamlit as st

# LangChain
from langchain_openai import ChatOpenAI


def create_model():
    return ChatOpenAI(
        model=st.secrets["OPENAI_MODEL"],
        api_key=st.secrets["OPENAI_API_KEY"],
        use_responses_api=True,
        max_retries=2,
    )