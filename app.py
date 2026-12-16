"""Web version of the chat. Run: python -m streamlit run app.py"""
import os

import streamlit as st

from chat_with_data import answer, load_csv, make_gemini

st.set_page_config(page_title="Chat with your data", page_icon="📊", layout="centered")

# Read the key from Streamlit secrets (used when deployed).
try:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass  # no secrets file: fall back to the environment variable

# Colours and styling
st.markdown("""
<style>
.banner {background: linear-gradient(120deg,#6d28d9,#db2777,#ea580c); border-radius:18px;
         padding:26px; text-align:center; margin-bottom:18px;}
.banner h1, .banner p {color:white; margin:0; padding:0;}
.card {border-radius:14px; padding:14px; text-align:center; color:white; margin-bottom:12px;}
.card b {font-size:30px; display:block;}
[data-testid="stChatMessage"] {border-left:5px solid #db2777; border-radius:12px;
                               background:rgba(109,40,217,0.10); padding:12px;}
.stButton button {background:linear-gradient(120deg,#0891b2,#2563eb); color:white;
                  border:none; border-radius:20px;}
.stButton button:hover {color:white; filter:brightness(1.15);}
</style>
<div class="banner"><h1>📊 Chat with your data</h1><p>Upload a CSV and ask in plain English</p></div>
""", unsafe_allow_html=True)


def card(column, colour, number, label):
    column.markdown(f'<div class="card" style="background:{colour}"><b>{number:,}</b>{label}</div>',
                    unsafe_allow_html=True)


def plain(text):
    """Stop symbols such as $ or * from being read as formatting."""
    for symbol in "\\`*_[]<>#$~":
        text = text.replace(symbol, "\\" + symbol)
    return text.replace("\n", "  \n")


def show(message):
    avatar = "🧑" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(plain(message["text"]))
        if message.get("sql"):
            with st.expander("How I got this (SQL)"):
                st.code(message["sql"], language="sql")


file = st.file_uploader("📁 Upload a CSV file", type="csv")

if not file:
    st.info("👆 Upload a CSV file to start.")
    st.stop()

df, conn = load_csv(file)
if st.session_state.get("file_id") != file.file_id:  # new file: start a new chat
    st.session_state.update(file_id=file.file_id, history=[], chat=[])

left, right = st.columns(2)
card(left, "#7c3aed", len(df), "rows")
card(right, "#0d9488", len(df.columns), "columns")
with st.expander("👀 Preview the data"):
    st.dataframe(df.head(10))

examples = ["How many rows are there?", f"What is the most common {df.columns[0]}?"]
clicked = None
for i, (column, text) in enumerate(zip(st.columns(2), examples)):
    if column.button(text, key=f"example{i}", use_container_width=True):
        clicked = text

for message in st.session_state.chat:
    show(message)

question = st.chat_input("Ask a question about your data") or clicked
if question:
    show({"role": "user", "text": question})
    with st.spinner("🤔 Thinking... this can take up to a minute"):
        try:
            reply, sql = answer(question, df, conn, make_gemini(), st.session_state.history)
        except Exception as error:
            reply, sql = f"⚠️ Error talking to the AI: {error}", None
    result = {"role": "assistant", "sql": sql,
              "text": reply or "⚠️ The AI sent back an empty answer. Please ask again."}
    show(result)
    st.session_state.chat += [{"role": "user", "text": question}, result]
