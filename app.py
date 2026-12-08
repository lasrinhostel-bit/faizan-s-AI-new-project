"""Streamlit interface. Run with: streamlit run app.py"""
import importlib.util
import os

import streamlit as st

# Load code.py by path (its name clashes with Python's built-in "code" module,
# so a normal "import code" would not work).
_spec = importlib.util.spec_from_file_location(
    "notebook_code", os.path.join(os.path.dirname(__file__), "code.py")
)
backend = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(backend)

st.set_page_config(page_title="MyNotebook AI", page_icon="📓", layout="wide")

st.session_state.setdefault("sources", {})
st.session_state.setdefault("messages", [])
st.session_state.setdefault("model", "gemini-2.5-flash")


def get_api_key():
    try:
        key = st.secrets["GEMINI_API_KEY"]
        if key:
            return key
    except Exception:
        pass
    return st.session_state.get("user_key")


def ask(prompt, history=None):
    key = get_api_key()
    if not key:
        return "⚠️ Add your free Gemini API key in the sidebar first."
    if not st.session_state.sources:
        return "⚠️ Upload at least one source first."
    try:
        return backend.ask_gemini(key, st.session_state.model,
                                  st.session_state.sources, prompt, history)
    except Exception as e:
        return f"❌ Error: {e}"


# ---------- sidebar ----------
with st.sidebar:
    st.title("📓 MyNotebook AI")
    if not get_api_key():
        st.text_input("Gemini API key (free)", type="password", key="user_key",
                      help="Get one free at aistudio.google.com/apikey")
    st.text_input("Model", key="model")

    st.subheader("Sources")
    files = st.file_uploader("Upload PDF, DOCX, TXT, MD", accept_multiple_files=True,
                             type=["pdf", "docx", "txt", "md"])
    if st.button("Add files") and files:
        for f in files:
            st.session_state.sources[f.name] = backend.read_file(f.name, f.read())
        st.rerun()

    url = st.text_input("…or paste a web page URL")
    if st.button("Add URL") and url:
        try:
            st.session_state.sources[url] = backend.read_url(url)
            st.rerun()
        except Exception as e:
            st.error(f"Could not read URL: {e}")

    for name in list(st.session_state.sources):
        c1, c2 = st.columns([5, 1])
        c1.caption(f"📄 {name[:35]}")
        if c2.button("✕", key=f"del_{name}"):
            del st.session_state.sources[name]
            st.rerun()

# ---------- main ----------
st.header("Your notebook")
tab_chat, tab_tools = st.tabs(["💬 Chat", "🛠️ Study tools"])

with tab_chat:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    q = st.chat_input("Ask something about your sources…")
    if q:
        with st.chat_message("user"):
            st.markdown(q)
        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                a = ask(q, st.session_state.messages)
            st.markdown(a)
        st.session_state.messages += [
            {"role": "user", "content": q},
            {"role": "assistant", "content": a},
        ]
    if st.session_state.messages and st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

with tab_tools:
    tools = {
        "📝 Summary": "Write a clear summary of all sources with key points as bullets.",
        "📚 Study guide": "Create a study guide: key terms with definitions, main concepts, and 5 review questions.",
        "❓ FAQ": "Create a FAQ with 8 questions and short answers based on the sources.",
        "🧠 Quiz": "Create a 5-question multiple-choice quiz with 4 options each, then an answer key.",
        "🗺️ Outline": "Create a hierarchical outline of the topics.",
    }
    cols = st.columns(len(tools))
    for col, (label, prompt) in zip(cols, tools.items()):
        if col.button(label, use_container_width=True):
            with st.spinner("Generating…"):
                st.session_state.tool_out = ask(prompt)
    if "tool_out" in st.session_state:
        st.markdown(st.session_state.tool_out)
        st.download_button("Download as .md", st.session_state.tool_out, "notes.md")
