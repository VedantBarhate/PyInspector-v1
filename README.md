# PyInspector

A Streamlit app that helps you understand a Python project, using AI summaries through the Groq API.

## Features

- A summary of each Python file, shown next to its source code
- An overall project summary
- A graph of likely dependencies between files
- A chat to ask questions about the codebase
- Export of the summaries as a Markdown report

## Setup

You need Python 3.9 or later and a Groq API key.

1. Install the packages:

```bash
pip install streamlit groq python-dotenv networkx matplotlib
```

2. Create a `.env` file in the project folder:

```
GROQ_API_KEY=your_api_key_here
```

Keep this file private and don't commit it.

> **Model notice:** The code uses `meta-llama/llama-4-scout-17b-16e-instruct`. Groq [shut it down for free and developer accounts](https://console.groq.com/docs/deprecations) on July 17, 2026. On those accounts, replace the model name in all three places in `groq_client.py` with a currently supported one. Groq's suggested replacements were `openai/gpt-oss-120b` and `qwen/qwen3.6-27b`; check that your choice is still available.

## How to Run

```bash
streamlit run app.py
```

1. Enter the path to a Python project folder.
2. Click **Analyze**.
3. View the results in **Summary & Graph**, or ask questions in **Q&A Chat**.

To download the report, click **Export as Markdown**, then **Download Report**.

## Project Files

| File | Purpose |
|---|---|
| `app.py` | Main app |
| `analyzer.py` | Reads imports, functions, classes and docstrings |
| `graph_builder.py` | Draws the dependency graph |
| `groq_client.py` | Creates summaries and answers questions |
| `utils.py` | Finds Python files and encodes the graph image |
| `groq_client2.py`, `temp1.py` | Alternate versions not used by `app.py` |

## Good to Know

- Code details such as imports, names, arguments and docstrings are sent to Groq. Chat requests also include file paths. Full source code is not sent as a whole by `groq_client.py`. Check that you're allowed to share this information.
- Every `.py` file in the folder and its subfolders is scanned, including virtual environments. Use a folder without them.
- A file that can't be read as UTF-8 or has a syntax error stops the analysis.
- Functions and methods defined with `async def` are not listed.
- The graph matches file names against import text, so some links may be wrong. Files with no links are not shown.
- Each chat question is answered on its own, without earlier chat messages.
- Results are cached. To rescan the same folder after changes, refresh the page.
