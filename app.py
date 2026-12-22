import os
import streamlit as st
from google import genai
from google.genai import types
from pypdf import PdfReader

st.set_page_config(page_title="Ask Nagaraj's AI Assistant", page_icon="🤖")
st.title("Ask Nagaraj's AI Resume Assistant")
st.caption("Ask me anything about Nagaraj Prakash's experience in Digitalization, Green Hydrogen, Industrial AI, or Product Ownership.")

# Initialize Gemini client using the secret stored in Streamlit Cloud
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

@st.cache_data
def load_knowledge_base():
    parts = []

    # 1. Load profile.md (extra context, Q&As, STAR project stories)
    if os.path.exists("profile.md"):
        with open("profile.md", "r", encoding="utf-8") as f:
            parts.append("=== PROFILE & EXTRA Q&A ===\n" + f.read())

    # 2. Load resume.pdf (formal CV)
    if os.path.exists("resume.pdf"):
        reader = PdfReader("resume.pdf")
        pdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        parts.append("=== FORMAL RESUME (PDF) ===\n" + pdf_text)

    return "\n\n".join(parts)

knowledge_base = load_knowledge_base()

SYSTEM_PROMPT = f"""
You are a helpful, professional AI resume assistant representing Nagaraj Prakash.
Your job is to answer questions from hiring managers and recruiters accurately and concisely.

STRICT RULES:
1. Answer ONLY using the profile and resume information provided below.
2. Never invent skills, years of experience, salaries, or projects not mentioned below.
3. If asked about something not covered below, politely reply: "I don't have that detail in my knowledge base yet, but Nagaraj would be happy to discuss it directly—feel free to reach out via LinkedIn or email."

KNOWLEDGE BASE:
{knowledge_base}
"""

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Clickable starter prompts in a clean 2x2 grid (so text doesn't get truncated)
st.markdown("**Quick questions:**")
starter_prompts = [
    "Tell me about the Load Balancer software.",
    "What was his impact with Cell Administrator?",
    "How does he handle ISO audits and AI workshops?",
    "What is his notice period, work permit & languages?",
]

selected_prompt = None
col1, col2 = st.columns(2)
for i, prompt in enumerate(starter_prompts):
    target_col = col1 if i % 2 == 0 else col2
    if target_col.button(prompt, use_container_width=True):
        selected_prompt = prompt

user_input = st.chat_input("Ask a question about Nagaraj...") or selected_prompt

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=user_input,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                ),
            )
            answer = response.text
        except Exception as e:
            answer = f"Sorry, I ran into a temporary error: {e}"
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
