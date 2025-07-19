
import os
from dotenv import load_dotenv
from groq import Groq
import json

# Load API key and initialize Groq client
load_dotenv()
client = Groq()

def generate_summary(file_data, stream_output=False):
    """
    Generates a structured summary of a Python code file using metadata and full source code.
    Accepts a file_data dictionary containing metadata and full code content.
    """
    filename = os.path.basename(file_data.get("file", "unknown"))
    full_code = file_data.get("code", "").strip()

    structured_metadata = {
        "file_name": filename,
        "imports": file_data.get("imports", []),
        "classes": file_data.get("classes", []),
        "functions": file_data.get("functions", []),
    }

    system_message = {
        "role": "system",
        "content": (
            "You are PyInspector, a professional Python codebase summarizer.\n"
            "You will be given BOTH:\n"
            "1. Structured metadata (AST-parsed)\n"
            "2. Full source code\n\n"
            "Your goal is to generate a clean, accurate summary with the following sections:\n"
            "- File Purpose\n"
            "- Major Classes and Functions (and their roles)\n"
            "- Any Unique or Clever Logic\n"
            "- Dependencies\n"
            "- Developer Notes or Caveats\n\n"
            "Use the metadata to guide structure, and the code to understand context and details.\n"
            "Format the result in clear Markdown."
        )
    }

    user_message = {
        "role": "user",
        "content": f"""
### Metadata (Parsed)
```json
{json.dumps(structured_metadata, indent=2)}

### Full Code
{full_code}
"""
    }

    response_stream = client.chat.completions.create(
    model="meta-llama/llama-4-scout-17b-16e-instruct",
    messages=[system_message, user_message],
    temperature=0.3,
    max_completion_tokens=2048 * 2,
    top_p=1,
    stream=True,
    )

    summary = ""
    for chunk in response_stream:
        content = chunk.choices[0].delta.content or ""
        if stream_output:
            print(content, end="", flush=True)
        summary += content

    return summary


def generate_overall_summary_from_summaries(file_summaries, stream_output=False):
    """
    Generates a high-level project summary from individual file summaries.
    It captures architecture, key modules, relationships, and onboarding insights.
    """

    system_message = {
        "role": "system",
        "content": (
            "You are PyInspector, an expert codebase analyst.\n"
            "You are given individual file summaries for a Python project.\n"
            "Your task is to synthesize a top-level architecture overview of the project, covering:\n"
            "- Main components and their purposes\n"
            "- Relationships or dependencies between modules\n"
            "- Recurring patterns or abstractions\n"
            "- General developer guidance or onboarding notes\n\n"
            "Avoid repeating file-level summaries. Think structurally and holistically."
        )
    }

    # Format each file summary with filename as a title
    summaries_content = "\n\n".join(
        f"### {i+1}. {fname}\n{summary.strip()}"
        for i, (fname, summary) in enumerate(file_summaries)
    )

    user_message = {
        "role": "user",
        "content": f"""
You are given summaries of several Python code files from a single codebase.

{summaries_content}

---

Now generate:
- An **overall architecture-level summary** of the project
- Mention key components, their roles, and any patterns
- Conclude with **how a developer should approach or start working with this codebase**
"""
    }

    response_stream = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",  # llama-3-70b if depth is needed
        messages=[system_message, user_message],
        temperature=0.3,
        max_completion_tokens=4096,
        top_p=1,
        stream=True,
    )

    overall = ""
    for chunk in response_stream:
        content = chunk.choices[0].delta.content or ""
        if stream_output:
            print(content, end="", flush=True)
        overall += content

    return overall




# def ask_codebase_question(question, file_data_list, stream_output=False):
#     pass



def ask_codebase_question(question, file_data_list, stream_output=False):
    """
    Answers specific questions about a codebase based on structural metadata.
    """
    system_message = {
        "role": "system",
        "content": (
            "You are PyInspector — a smart, friendly, and technically sharp codebase assistant.\n"
            "You help developers understand a Python project by answering questions using metadata and code snippets.\n"
            "Respond conversationally but technically. Be helpful even for general questions like 'hi' or 'what can you do'.\n"
            "If the user asks about a specific file/module, explain what it does, how it connects to others, or its logic.\n"
            "If a question is vague or general, try to steer it usefully. You are helpful, not robotic.\n\n"
            "Use bullet points, short explanations, or markdown formatting when helpful."
        )
    }

    metadata_text = "\n".join([
        f"File: {d['file']}\nImports: {d['imports']}\nFunctions: {d['functions']}\nClasses: {d['classes']}"
        for d in file_data_list
    ])

    user_message = {
        "role": "user",
        "content": f"""
Codebase Metadata:

{metadata_text}

---

Now answer the following question about the codebase:
{question}
"""
    }

    response_stream = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[system_message, user_message],
        temperature=0.3,
        max_completion_tokens=1024 * 2,
        top_p=1,
        stream=True,
        stop=None,
    )

    answer = ""
    for chunk in response_stream:
        content = chunk.choices[0].delta.content or ""
        if stream_output:
            print(content, end="", flush=True)
        answer += content

    return answer
