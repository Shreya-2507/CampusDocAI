import streamlit as st
from qa import ask_question

st.set_page_config(
    page_title="CampusDoc AI",
    page_icon="📚",
    layout="centered"
)

st.title("📚 CampusDoc AI")
st.caption("Your AI assistant for the AICTE AI & DS curriculum")

st.info("Ask questions about the curriculum. Answers are generated locally using Qwen3 1.7B.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept a new question
question = st.chat_input("Ask something about the curriculum...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the curriculum and generating an answer..."):
            try:
                answer = ask_question(question)
                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:
                st.error(f"Something went wrong: {error}")
