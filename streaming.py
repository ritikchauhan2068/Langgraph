
import streamlit as st
import uuid

from backend import chatbot
from langchain_core.messages import HumanMessage, AIMessage


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="wide"
)


# =====================================================
# 2. SESSION STATE
# =====================================================

if "chats" not in st.session_state:
    st.session_state.chats = []

if "current_thread" not in st.session_state:

    thread_id = str(uuid.uuid4())

    st.session_state.chats.append({
        "thread_id": thread_id,
        "title": "New Chat"
    })

    st.session_state.current_thread = thread_id


# =====================================================
# 3. CHAT CONFIGURATION
# =====================================================

def get_config(thread_id):

    return {
        "configurable": {
            "thread_id": thread_id
        }
    }


# =====================================================
# 4. HELPER FUNCTION
# =====================================================

def extract_content(content):

    if isinstance(content, str):
        return content

    elif isinstance(content, list):

        text = ""

        for item in content:

            if isinstance(item, dict):

                if item.get("type") == "text":
                    text += item.get("text", "")

        return text

    return ""


# =====================================================
# 5. SIDEBAR
# =====================================================

with st.sidebar:

    st.title("🤖 My AI Chatbot")

    # New Chat Button
    if st.button(
        "＋ New Chat",
        use_container_width=True
    ):

        thread_id = str(uuid.uuid4())

        st.session_state.chats.insert(
            0,
            {
                "thread_id": thread_id,
                "title": "New Chat"
            }
        )

        st.session_state.current_thread = thread_id

        st.rerun()

    st.divider()

    st.subheader("💬 Chat History")

    # Display Previous Chats
    for chat in st.session_state.chats:

        is_active = (
            chat["thread_id"]
            == st.session_state.current_thread
        )

        if st.button(
            f"{'🟢 ' if is_active else '💬 '}{chat['title']}",
            key=chat["thread_id"],
            use_container_width=True
        ):

            st.session_state.current_thread = chat["thread_id"]

            st.rerun()


# =====================================================
# 6. CURRENT THREAD
# =====================================================

thread_id = st.session_state.current_thread

CONFIG = get_config(thread_id)


# =====================================================
# 7. LOAD CHAT HISTORY
# =====================================================

messages = []

try:

    state = chatbot.get_state(CONFIG)

    if state and state.values:

        messages = state.values.get("messages", [])

except Exception as e:

    st.warning(f"Could not load chat history: {e}")


# =====================================================
# 8. MAIN CHAT WINDOW
# =====================================================

st.title("🤖 AI Assistant")

st.caption("Powered by LangGraph")


# =====================================================
# 9. DISPLAY PREVIOUS MESSAGES
# =====================================================

for message in messages:

    if isinstance(message, HumanMessage):

        role = "user"

    elif isinstance(message, AIMessage):

        role = "assistant"

    else:

        continue

    content = extract_content(message.content)

    with st.chat_message(role):

        st.markdown(content)


# =====================================================
# 10. USER INPUT
# =====================================================

user_input = st.chat_input("Ask anything...")


if user_input:

    # -----------------------------------------------
    # DISPLAY USER MESSAGE
    # -----------------------------------------------

    with st.chat_message("user"):

        st.markdown(user_input)


    # -----------------------------------------------
    # GENERATE AI RESPONSE
    # -----------------------------------------------

    try:

        with st.chat_message("assistant"):

            response_placeholder = st.empty()

            ai_response = ""

            # LangGraph Streaming
            for chunk, metadata in chatbot.stream(

                {
                    "messages": [
                        HumanMessage(content=user_input)
                    ]
                },

                config=CONFIG,

                stream_mode="messages"

            ):

                # Extract message content
                if isinstance(chunk, AIMessage):

                    content = extract_content(chunk.content)

                    ai_response += content

                    # Display streaming response
                    response_placeholder.markdown(
                        ai_response + "▌"
                    )

            # Display final response
            response_placeholder.markdown(ai_response)


        # -------------------------------------------
        # UPDATE CHAT TITLE
        # -------------------------------------------

        for chat in st.session_state.chats:

            if chat["thread_id"] == thread_id:

                if chat["title"] == "New Chat":

                    chat["title"] = user_input[:30]

                break


        # Refresh sidebar with updated title
        st.rerun()


    except Exception as e:

        st.error(f"Error generating response: {str(e)}")
