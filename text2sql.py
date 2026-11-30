import os
import sys
from schema_utils import build_schema_text
from llm import ask, parse_json

SYSTEM_PROMPT = """You are an expert SQLite analyst.
Convert the user's question into ONE valid SQLite SELECT query.

Return ONLY a JSON object with two keys:
  "explanation": 1-2 short sentences saying which tables you use and how you
                 compute the answer. Write it in the SAME LANGUAGE as the question.
  "sql": the SQLite query (SELECT only, no markdown).

Rules:
- Use only tables and columns present in the schema. Never invent any.
- Use the listed values and relations to build correct filters and joins.
- Follow the user's context and business rules when given.
- Never write INSERT, UPDATE, DELETE, DROP, ALTER.
- If the question cannot be answered with this schema, set "sql" to
  "CANNOT_ANSWER" and explain why in "explanation".

DATABASE SCHEMA:
{schema}

USER CONTEXT (may be empty):
{context}

USER EXAMPLES (may be empty):
{examples}
"""


def format_examples(examples):
    return "\n".join(f"Q: {q}\nSQL: {s}" for q, s in (examples or []))


def generate_sql(question, db_path, context="", examples=None):
    prompt = SYSTEM_PROMPT.format(
        schema=build_schema_text(db_path),
        context=context or "(none)",
        examples=format_examples(examples) or "(none)",
    )

    def validate(text):
        data = parse_json(text)
        return data["explanation"].strip(), data["sql"].strip().rstrip(";")

    return ask(prompt, question, validate=validate)


def draft_context(db_path):
    """Let the model write a first description of the database for the user to edit."""
    prompt = (
        "Here is a database schema with sample values. Write a short plain-text "
        "description: what the data is about, what each table represents, what "
        "the important columns mean, and likely business rules (e.g. how to "
        "compute totals, which statuses to exclude). Mark guesses with '(to verify)'.\n\n"
        + build_schema_text(db_path)
    )
    return ask(prompt, "Write the description now.").strip()


def load_context(path="context.txt"):
    return open(path, encoding="utf-8").read() if os.path.exists(path) else ""


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:\n  python text2sql.py <db_file> describe   (draft context.txt)\n"
              "  python text2sql.py <db_file>             (ask questions)")
        sys.exit()

    db = sys.argv[1]

    if len(sys.argv) > 2 and sys.argv[2] == "describe":
        text = draft_context(db)
        with open("context.txt", "w", encoding="utf-8") as f:
            f.write(text)
        print(text)
        print("\nSaved to context.txt. Edit it, then run without 'describe'.")
        sys.exit()

    context = load_context()
    print(f"Database: {db} | context loaded: {bool(context)} | type 'q' to quit\n")
    while True:
        q = input("Question: ").strip()
        if q.lower() in ("q", "quit", "exit"):
            break
        if not q:
            continue
        try:
            explanation, sql = generate_sql(q, db, context)
            print(f"\nExplanation: {explanation}\nSQL: {sql}\n")
        except RuntimeError as e:
            print(f"\n{e}\n")