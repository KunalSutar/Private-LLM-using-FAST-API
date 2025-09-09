import streamlit as st
import requests
from streamlit_chat import message
import uuid

st.set_page_config(page_title="ChatGPT Clone", layout="wide")
st.title("🤖 ChatGPT-style LLM Chatbot")

# Generate a unique session_id for each user (first time only)
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for i, msg in enumerate(st.session_state.messages):
    is_user = msg["role"] == "user"
    message(msg["content"], is_user=is_user, key=str(i))

# Chat input
with st.container():
    st.markdown("---")
    col1, col2 = st.columns([6, 1])
    with col1:
        user_input = st.text_input(
            label="Ask anything",
            placeholder="Ask anything",
            key="chat_input",
            label_visibility="collapsed"
        )
    with col2:
        send = st.button("Send", use_container_width=True)

# Handle send
if send and user_input.strip():
    st.session_state.messages.append({"role": "user", "content": user_input})

    try:
        response = requests.post(
            "http://127.0.0.1:8000/generate",  # replace with ngrok URL if remote
            json={
                "prompt": user_input,
                "session_id": st.session_state.session_id
            }
        )
        if response.status_code == 200:
            reply = response.json()["response"]
        else:
            reply = f"❌ Error {response.status_code}: {response.text}"
    except Exception as e:
        reply = f"⚠️ Failed to connect to FastAPI: {e}"

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.experimental_rerun()
