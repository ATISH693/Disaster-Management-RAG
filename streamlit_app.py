import streamlit as st

from workflow.workflow import DisasterChatbot

def generate_chat_title(query: str) -> str:
    words = query.strip().split()

    title = " ".join(words[:5])

    if len(words) > 5:
        title += "..."

    return title


st.set_page_config(
    page_title="ResilienceAI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 ResilienceAI : Disaster Management Assistant")


# -------------------------
# Initialize Session State
# -------------------------

if "chats" not in st.session_state:

    first_chat = "New Chat"

    st.session_state.chats = {
        first_chat: {
            "bot": DisasterChatbot(),
            "messages": []
        }
    }

    st.session_state.current_chat = first_chat


# -------------------------
# Sidebar
# -------------------------

with st.sidebar:


    with st.sidebar.expander("ℹ️ System Information"):

        st.markdown("""
        **Intent & Topic Detection**
        - Llama 3.1 8B

        **Response Generation**
        - Llama 3.3 70B

        **Embedding Model**
        - BAAI BGE Small v1.5

        **Reranker**
        - MS MARCO MiniLM-L6-v2
        """)

    st.divider()

    st.header("💬 Chats")

    if st.button("➕ New Chat"):

        chat_name = "New Chat"

        count = 2
        while chat_name in st.session_state.chats:
            chat_name = f"New Chat {count}"
            count += 1

        st.session_state.chats[chat_name] = {
            "bot": DisasterChatbot(),
            "messages": []
        }

        st.session_state.current_chat = chat_name

    st.divider()

    for chat_name in st.session_state.chats.keys():

        if st.button(chat_name):

            st.session_state.current_chat = chat_name
    


# -------------------------
# Current Chat
# -------------------------

current_chat = st.session_state.chats[
    st.session_state.current_chat
]

bot = current_chat["bot"]

messages = current_chat["messages"]


# -------------------------
# Display Messages
# -------------------------

for message in messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# -------------------------
# User Input
# -------------------------

query = st.chat_input("Ask your question...")

if query:

    messages.append(
        {
            "role": "user",
            "content": query
        }
    )

    with st.chat_message("user"):

        st.markdown(query)

    with st.spinner("Thinking..."):

        response = bot.chat(query)

    with st.chat_message("assistant"):

        st.markdown(response)

    messages.append(
        {
            "role": "assistant",
            "content": response
        }
    )

    # Rename the chat after the first message
    current_chat_name = st.session_state.current_chat

    if current_chat_name.startswith("New Chat"):

        new_title = generate_chat_title(query)

        # Prevent duplicate chat names
        original_title = new_title
        count = 2

        while new_title in st.session_state.chats:
            new_title = f"{original_title} ({count})"
            count += 1

        st.session_state.chats[new_title] = st.session_state.chats.pop(current_chat_name)

        st.session_state.current_chat = new_title

        st.rerun()