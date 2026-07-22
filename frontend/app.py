"""
Streamlit Chat UI for the IIT BHU Math Department RAG System.
Connects to the FastAPI backend.
"""
import streamlit as st
import requests
import json

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="IIT BHU Math Dept AI Assistant",
    page_icon="🧮",
    layout="wide",
)

# --- Custom CSS ---
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0a1931 0%, #11294d 100%);
        color: #f8f9fa;
    }
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #1a1a4e, #2d2d7e);
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(212, 175, 55, 0.3);
    }
    .main-header h1 {
        color: #d4af37;
        font-size: 1.8rem;
        margin-bottom: 0.2rem;
    }
    .main-header p {
        color: #a0aec0;
        font-size: 0.95rem;
    }
    .source-chip {
        display: inline-block;
        background: rgba(79, 70, 229, 0.2);
        border: 1px solid rgba(79, 70, 229, 0.4);
        border-radius: 16px;
        padding: 4px 12px;
        margin: 2px 4px;
        font-size: 0.8rem;
        color: #a5b4fc;
    }
    div[data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("""
<div class="main-header">
    <h1>🧮 Department of Mathematical Sciences</h1>
    <p>IIT (BHU) Varanasi — AI Knowledge Assistant</p>
</div>
""", unsafe_allow_html=True)

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Display Chat History ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            source_html = " ".join(
                [f'<span class="source-chip">📄 {s["filename"]}</span>' for s in message["sources"]]
            )
            st.markdown(f"**Sources:** {source_html}", unsafe_allow_html=True)

# --- Chat Input ---
if prompt := st.chat_input("Ask about courses, faculty, specializations..."):
    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Build conversation history for the API
    history = []
    for msg in st.session_state.messages[:-1]:  # Exclude the current message
        if msg["role"] in ("user", "assistant"):
            history.append({"role": msg["role"], "content": msg["content"]})

    # Call API
    with st.chat_message("assistant"):
        with st.spinner("Searching knowledge base..."):
            try:
                response = requests.post(
                    f"{API_URL}/query",
                    json={"question": prompt, "history": history},
                    timeout=120,
                )
                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    sources = data.get("sources", [])

                    st.markdown(answer)
                    if sources:
                        source_html = " ".join(
                            [f'<span class="source-chip">📄 {s["filename"]}</span>' for s in sources]
                        )
                        st.markdown(f"**Sources:** {source_html}", unsafe_allow_html=True)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    })
                else:
                    error_msg = f"API Error: {response.status_code} — {response.text}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
            except requests.exceptions.ConnectionError:
                err = "❌ Cannot connect to the backend API. Make sure the FastAPI server is running on port 8000."
                st.error(err)
                st.session_state.messages.append({"role": "assistant", "content": err})
            except Exception as e:
                err = f"❌ An error occurred: {e}"
                st.error(err)
                st.session_state.messages.append({"role": "assistant", "content": err})

# --- Sidebar ---
with st.sidebar:
    st.markdown("### 💡 Example Questions")
    examples = [
        "Who is the head of the department?",
        "What courses are in Semester 3 of IDD?",
        "Which faculty work on Fractional Calculus?",
        "List all staff members with their email.",
        "What are the research specializations?",
    ]
    for ex in examples:
        if st.button(ex, key=ex):
            st.session_state["_rerun_prompt"] = ex
            st.rerun()

    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Powered by Groq (Llama 3.3 70B) + Qdrant + BGE")
