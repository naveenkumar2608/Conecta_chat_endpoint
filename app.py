import streamlit as st
import requests
import uuid

# Configuration
BASE_URL = "http://localhost:8000/api/v1"

st.set_page_config(page_title="Conecta AI Coach", page_icon="🤖", layout="wide")

# Custom CSS for premium look
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #1e293b;
        border-left: 5px solid #3b82f6;
    }
    .assistant-message {
        background-color: #0f172a;
        border-left: 5px solid #10b981;
    }
    .sidebar-session {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.5rem;
        border-radius: 5px;
        margin-bottom: 0.2rem;
        cursor: pointer;
        transition: background-color 0.3s;
    }
    .sidebar-session:hover {
        background-color: #1e293b;
    }
    .stButton > button {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        height: 3.5rem !important;
        width: 100% !important;
        border-radius: 8px !important;
        padding-left: 12px !important;
        gap: 8px !important;
    }
    .stButton > button p {
        display: flex !important;
        align-items: center !important;
        margin: 0 !important;
        line-height: normal !important;
        font-size: 0.95rem !important;
        text-align: left !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "history" not in st.session_state:
    st.session_state.history = []
if "initialized" not in st.session_state:
    st.session_state.initialized = False

def fetch_history():
    try:
        response = requests.get(f"{BASE_URL}/history")
        if response.status_code == 200:
            st.session_state.history = response.json()
    except Exception as e:
        st.error(f"Failed to fetch history: {e}")

def load_session(session_id):
    try:
        response = requests.get(f"{BASE_URL}/c/{session_id}")
        if response.status_code == 200:
            session_data = response.json()
            st.session_state.current_session_id = str(session_id)
            st.session_state.messages = session_data.get("messages", [])
            # Update URL
            st.query_params["session_id"] = str(session_id)
            return True
    except Exception as e:
        st.error(f"Failed to load session: {e}")
    return False

def delete_session(session_id):
    try:
        response = requests.delete(f"{BASE_URL}/c/{session_id}")
        if response.status_code == 204:
            if st.session_state.current_session_id == str(session_id):
                st.session_state.current_session_id = None
                st.session_state.messages = []
                st.query_params.clear()
            fetch_history()
            st.rerun()
    except Exception as e:
        st.error(f"Failed to delete session: {e}")

# Handle URL parameters on first load
if not st.session_state.initialized:
    url_session_id = st.query_params.get("session_id")
    if url_session_id:
        load_session(url_session_id)
    st.session_state.initialized = True

# Sidebar
with st.sidebar:
    st.title("🤖 Conecta AI")
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.current_session_id = None
        st.session_state.messages = []
        st.query_params.clear()
        st.rerun()
    
    st.divider()
    st.subheader("Recent Chats")
    fetch_history()
    
    for session in st.session_state.history:
        session_id = str(session["id"])
        title = session.get("title", "Untitled Chat")
        
        # Highlight active session
        is_active = st.session_state.current_session_id == session_id
        
        # Create a container for the row to help with alignment
        col1, col2 = st.sidebar.columns([0.80, 0.20])
        
        with col1:
            count = session.get("query_count", 0)
            button_label = f"💬 {title[:15]}... ({count})"
            if st.button(button_label, key=f"session_{session_id}", use_container_width=True, type="secondary" if not is_active else "primary"):
                if load_session(session_id):
                    st.rerun()
        
        with col2:
            # Use a div to help vertical alignment if needed, but streamlit columns are usually okay
            if st.button("🗑️", key=f"del_{session_id}", use_container_width=True):
                delete_session(session_id)

# Main Chat Interface
st.title("Conecta Coach Chat")

# Display Messages
for msg in st.session_state.messages:
    role = msg["role"]
    with st.chat_message(role):
        st.markdown(msg["content"])

# Chat Input
if prompt := st.chat_input("Type your message here..."):
    # Display user message immediately
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Handle API calls
    try:
        if st.session_state.current_session_id is None:
            # Start new chat
            response = requests.post(f"{BASE_URL}/chat", json={"query": prompt})
            if response.status_code == 200:
                data = response.json()
                st.session_state.current_session_id = str(data["id"])
                st.session_state.messages = data["messages"]
                st.query_params["session_id"] = str(data["id"])
                st.rerun()
        else:
            # Continue existing chat
            response = requests.post(
                f"{BASE_URL}/c/{st.session_state.current_session_id}", 
                json={"query": prompt}
            )
            if response.status_code == 200:
                # Re-load full session to get assistant message
                if load_session(st.session_state.current_session_id):
                    st.rerun()
    except Exception as e:
        st.error(f"Error communicating with backend: {e}")
 