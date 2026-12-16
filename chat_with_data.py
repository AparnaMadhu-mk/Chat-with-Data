"""Chat with your data: ask questions about a CSV file in plain English.

Setup:
    pip install pandas google-genai
    Get a free key at https://aistudio.google.com/apikey
    export GEMINI_API_KEY="your-key"        (Windows PowerShell: $env:GEMINI_API_KEY="your-key")

Run:
    python chat_with_data.py your_dataset.csv
"""
import os
import re
import sqlite3
import sys
import time

import pandas as pd

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MAX_ROWS = 50  # most result rows sent back to the model


def load_csv(path):
    """Load the CSV into an in-memory SQLite table called 'data'."""
    try:
        df = pd.read_csv(path)
    except UnicodeDecodeError:
        if hasattr(path, "seek"):
            path.seek(0)  # uploaded file: rewind before retrying
        df = pd.read_csv(path, encoding="latin-1")
    df.columns = [re.sub(r"\W+", "_", str(c).strip()).strip("_").lower() for c in df.columns]
    conn = sqlite3.connect(":memory:")
    df.to_sql("data", conn, index=False)

    # Block anything except reading, since the SQL is written by an AI.
    allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ,
               sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
    conn.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY)
    return df, conn


def describe(df):
    """Summarise the columns so the model knows what it can query."""
    lines = [f"Table 'data' has {len(df)} rows. Columns:"]
    for col in df.columns:
        values = df[col].dropna()
        info = f"- {col} ({df[col].dtype})"
        if pd.api.types.is_numeric_dtype(values) and len(values):
            info += f", range {values.min()} to {values.max()}"
        else:
            info += f", examples: {[str(v)[:40] for v in values.unique()[:8]]}"
        lines.append(info)
    return "\n".join(lines)


def make_gemini():
    """Return a function that sends a prompt to Gemini and returns the text."""
    from google import genai
    from google.genai import types

    client = genai.Client()  # reads GEMINI_API_KEY

    def ask_llm(system, prompt):
        for attempt in range(3):
            try:
                reply = client.models.generate_content(
                    model=MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(system_instruction=system),
                )
                return (reply.text or "").strip()
            except Exception as error:
                # Free tier has rate limits and occasional busy errors: wait and retry.
                if attempt < 2 and any(code in str(error) for code in ("429", "503")):
                    time.sleep(20)
                else:
                    raise

    return ask_llm


def answer(question, df, conn, ask_llm, history):
    """Question -> SQL -> run on the real data -> plain-English answer."""
    sql_rules = (
        "You write SQLite queries. Reply with ONE SELECT query only, no explanation. "
        "If the data cannot answer the question, reply exactly: CANNOT\n\n" + describe(df)
    )
    past = "".join(f"Earlier question: {q}\nSQL used: {s}\n" for q, s in history[-3:])
    prompt = f"{past}Question: {question}"

    for attempt in range(2):
        sql = re.sub(r"^```(?:sql)?|```$", "", ask_llm(sql_rules, prompt).strip()).strip()
        if sql.upper().startswith("CANNOT"):
            return "This dataset doesn't have what's needed to answer that.", None
        try:
            cursor = conn.execute(sql)
            columns = [c[0] for c in cursor.description]
            rows = cursor.fetchmany(MAX_ROWS + 1)
            break
        except (sqlite3.Error, sqlite3.Warning, TypeError) as error:
            prompt += f"\nThis query failed: {sql}\nError: {error}\nFix it."
    else:
        return "I couldn't build a working query. Try rephrasing the question.", None

    note = f" (only the first {MAX_ROWS} rows are shown)" if len(rows) > MAX_ROWS else ""
    result = f"Columns: {columns}\nRows{note}: {rows[:MAX_ROWS]}"
    reply = ask_llm(
        "Answer the question in one to three plain sentences using ONLY the query result. "
        "Mention ties. If the result is empty, say no matching data was found.",
        f"Question: {question}\nSQL: {sql}\n{result}",
    )
    history.append((question, sql))
    return reply, sql


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python chat_with_data.py your_dataset.csv")
    if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
        sys.exit("Set the GEMINI_API_KEY environment variable first.")

    df, conn = load_csv(sys.argv[1])
    ask_llm = make_gemini()
    history = []
    print(f"Loaded {len(df)} rows. Columns: {', '.join(df.columns)}")
    print("Ask a question, or type 'exit' to quit.")

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in ("exit", "quit"):
            break
        if not question:
            continue
        try:
            reply, sql = answer(question, df, conn, ask_llm, history)
        except Exception as error:
            print(f"Error talking to the AI: {error}")
            continue
        print(f"Bot: {reply}")
        if sql:
            print(f"     [SQL: {sql}]")


if __name__ == "__main__":
    main()
