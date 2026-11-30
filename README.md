# Text-to-SQL Generator

Ask a question in plain language (English, French, ...) and get a SQL query plus a short explanation, for **any SQLite database**.

It uses free models from [OpenRouter](https://openrouter.ai), so it costs nothing to run. If one free model is overloaded or fails, the next one is tried automatically.

## Features

- Works with any SQLite database: the schema (tables, columns, keys, relations, sample values) is read automatically.
- Optional context file where you describe your data and business rules in plain text.
- Optional AI-drafted context: the model writes a first description you can edit.
- Explanation returned in the same language as the question.
- Automatic fallback across free OpenRouter models.
- Optional user-provided examples (question + SQL) to improve accuracy.

## Project structure

```
text-to-sql/
├── text2sql.py        # Main entry point (CLI): schema + question -> explanation + SQL
├── llm.py             # OpenRouter client, free-model discovery and fallback
├── schema_utils.py    # Reads any SQLite database and describes it for the model
├── create_db.py       # Builds a demo e-commerce database (sample.db)
├── requirements.txt   # Python dependencies
├── .env.example       # Template for your API key
├── .gitignore
└── README.md
```

## Quick start

**1. Clone and install**

```bash
git clone https://github.com/<your-username>/text-to-sql.git
cd text-to-sql
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

**2. Add your API key**

Get a free key at https://openrouter.ai/keys, then:

```bash
cp .env.example .env      # Windows: copy .env.example .env
```

Open `.env` and set `OPENROUTER_API_KEY`.

**3. Create the demo database (optional)**

```bash
python create_db.py
```

**4. Run**

```bash
python text2sql.py sample.db
```

```
Question: Top 3 products by total revenue
[model used: ...]
Explanation: Revenue is quantity times price, summed per product.
SQL: SELECT p.name, SUM(oi.quantity * p.price) AS revenue FROM ...
```

## Use your own database

```bash
python text2sql.py path/to/your.db describe   # AI drafts context.txt
# edit context.txt: fix mistakes, add your business rules
python text2sql.py path/to/your.db            # ask questions
```

Example of a useful `context.txt`:

```
Prices are in MAD. Revenue excludes cancelled orders.
"Best customers" means highest revenue, not most orders.
```

When a query is wrong, the best fix is usually a new line in `context.txt`, not a code change.

## Configuration (`.env`)

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | Yes | Your OpenRouter key |
| `PREFERRED_MODELS` | No | Comma-separated free model IDs (ending in `:free`) tried first |

## How it works

1. `schema_utils.py` inspects the database and builds a text description of it.
2. `text2sql.py` combines the schema, your context and your examples into a prompt.
3. `llm.py` lists the currently free OpenRouter models and tries them in order until one returns valid JSON (`explanation` + `sql`).

## Limitations

- SQLite only for now.
- Free models are rate-limited and vary in quality; pin the best ones in `PREFERRED_MODELS`.
- Generated SQL is **not executed yet** and not yet checked for safety (see roadmap).

## Roadmap

- [x] Schema auto-detection
- [x] User context and AI-drafted context
- [x] OpenRouter free-model fallback
- [ ] Safety checks: allow SELECT only, block anything that modifies data
- [ ] Execute the query (read-only connection) and display results
- [ ] Streamlit web interface
- [ ] Self-correction: retry when the SQL raises an error
- [ ] Save approved question/SQL pairs as examples
- [ ] Support PostgreSQL and MySQL
- [ ] Automated tests

## Contributing

Issues and pull requests are welcome. Please keep changes small and focused, and never commit your `.env` file.

## License

MIT