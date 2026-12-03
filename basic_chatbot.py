
import streamlit as st
import uuid

from backend import chatbot
from langchain_core.messages import HumanMessage

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

# ---------------- SESSION STATE ----------------

if "chats" not in st.session_state:
    st.session_state.chats = []

if "current_thread" not in st.session_state:
    thread_id = str(uuid.uuid4())

    st.session_state.chats.append({
        "thread_id": thread_id,
        "title": "New Chat"
    })

    st.session_state.current_thread = thread_id


# ---------------- CHAT CONFIG ----------------

def get_config(thread_id):
    return {
        "configurable": {
            "thread_id": thread_id
        }
    }


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("My AI Chatbot")

    if st.button("＋ New Chat", use_container_width=True):

        thread_id = str(uuid.uuid4())

        st.session_state.chats.insert(0, {
            "thread_id": thread_id,
            "title": "New Chat"
        })

        st.session_state.current_thread = thread_id

        st.rerun()

    st.divider()

    st.subheader("Chat History")

    for chat in st.session_state.chats:

        if st.button(
            chat["title"],
            key=chat["thread_id"],
            use_container_width=True
        ):

            st.session_state.current_thread = chat["thread_id"]

            st.rerun()


# ---------------- CURRENT THREAD ----------------

thread_id = st.session_state.current_thread

CONFIG = get_config(thread_id)

# ---------------- LOAD CHAT HISTORY ----------------

try:
    state = chatbot.get_state(CONFIG)
    messages = state.values.get("messages", [])

except Exception:
    messages = []


# ---------------- MAIN CHAT WINDOW ----------------

st.title("AI Assistant")



# Display previous messages

for message in messages:

    if message.type == "human":
        role = "user"

    elif message.type == "ai":
        role = "assistant"

    else:
        continue

    content = message.content

    if isinstance(content, list):
        content = "".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict)
            and item.get("type") == "text"
        )

    with st.chat_message(role):
        st.write(content)


# ---------------- USER INPUT ----------------

user_input = st.chat_input("Ask anything...")

if user_input:

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)

    try:

       
        response = chatbot.stream(
            {
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config=CONFIG, 
            stream_mode='messages'
        )

        # Extract AI response
        content = response["messages"][-1].content

        if isinstance(content, list):
            ai_message = "".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict)
                and item.get("type") == "text"
            )
        else:
            ai_message = content

        # Display AI response
        with st.chat_message("assistant"):
            st.write(ai_message)

        # Update chat title using first user message
        for chat in st.session_state.chats:

            if chat["thread_id"] == thread_id:

                if chat["title"] == "New Chat":
                    chat["title"] = user_input[:30]

                break

    except Exception as e:
        st.error(f"Error: {e}")
