import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

api_key = st.secrets.get("GROQ_API_KEY")

MODEL = (
    st.secrets.get("MODEL")
    or os.getenv("MODEL")
    or "openai/gpt-oss-120b"
)

client = Groq(api_key=api_key)


def ask_llm(system_prompt, user_prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content