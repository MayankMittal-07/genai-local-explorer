import streamlit as st
import requests
import json

# Page Configuration
st.set_page_config(
    page_title="GenAI Local Assistant",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS for Premium Design
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #1e1e2e 0%, #11111b 100%);
        color: #cdd6f4;
    }
    .chat-bubble {
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        border: 1px solid #313244;
    }
    .user-bubble {
        background-color: #45475a;
    }
    .ai-bubble {
        background-color: #313244;
        border-left: 5px solid #89b4fa;
    }
    h1 {
        color: #89b4fa !important;
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 GenAI Local Explorer")
st.markdown("---")

# Session state to store chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.container():
        bubble_class = "user-bubble" if message["role"] == "user" else "ai-bubble"
        st.markdown(f"""
        <div class="chat-bubble {bubble_class}">
            <b>{"You" if message["role"] == "user" else "Assistant"}:</b><br>{message["content"]}
        </div>
        """, unsafe_allow_html=True)

# User input
with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("Ask something...", placeholder="What is RAG?")
    submitted = st.form_submit_button("Send")

if submitted and user_input:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Display the new user message immediately
    with st.container():
        st.markdown(f"""<div class="chat-bubble user-bubble"><b>You:</b><br>{user_input}</div>""", unsafe_allow_html=True)

    # API Call with Streaming
    try:
        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""
            
            # Call FastAPI with stream=True
            with requests.get(f"http://localhost:8000/chat?query={user_input}", stream=True) as r:
                for chunk in r.iter_content(chunk_size=None, decode_unicode=True):
                    if chunk:
                        full_response += chunk
                        response_placeholder.markdown(f"""
                        <div class="chat-bubble ai-bubble">
                            <b>Assistant:</b><br>{full_response}
                        </div>
                        """, unsafe_allow_html=True)
            
            st.session_state.messages.append({"role": "assistant", "content": full_response})
    except Exception as e:
        st.error(f"Connection Error: {str(e)}")

    st.rerun()

# Sidebar info
st.sidebar.title("System Status")
st.sidebar.info("""
- **Backend**: FastAPI (Port 8000)
- **LLM**: Phi-3 (Local via Ollama)
- **UI**: Streamlit
""")

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
