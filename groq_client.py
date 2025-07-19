# import os
# from dotenv import load_dotenv
# from groq import Groq

# # Load API key and initialize Groq client
# load_dotenv()
# client = Groq()

# def generate_summary(file_data, stream_output=False):
#     """
#     Generates a clean, structured summary of a code file to help onboard a developer.
#     """
#     system_message = {
#         "role": "system",
#         "content": (
#             "You are a senior software engineer and documentation expert. "
#             "Your job is to help onboard new developers by producing high-quality summaries of code files. "
#             "Your summaries must be:\n"
#             "- Concise but informative\n"
#             "- Easy to understand for new team members\n"
#             "- Written in a professional, friendly tone\n"
#             "- Focused on what the file does, how it's organized, and any notable patterns or dependencies"
#         )
#     }

#     filename = os.path.basename(file_data.get('file', 'unknown'))

#     user_content = f"""
# Please analyze the following metadata and structure of a Python file, and generate a high-quality onboarding summary.

# ## File Name
# {filename}

# ## Imports
# {file_data.get('imports', 'None')}

# ## Functions
# {file_data.get('functions', 'None')}

# ## Classes
# {file_data.get('classes', 'None')}

# ---

# Please provide:
# - A clear summary of the file's purpose.
# - A breakdown of its key components (e.g. major classes/functions).
# - Any important dependencies or usage context.
# - Anything a developer should know before modifying or using this file.
# """

#     user_message = {"role": "user", "content": user_content.strip()}

#     response_stream = client.chat.completions.create(
#         model="meta-llama/llama-4-scout-17b-16e-instruct",
#         messages=[system_message, user_message],
#         temperature=0.3,
#         max_completion_tokens=1024*3,
#         top_p=1,
#         stream=True,
#         stop=None,
#     )

#     summary = ""
#     for chunk in response_stream:
#         content = chunk.choices[0].delta.content or ""
#         if stream_output:
#             print(content, end="", flush=True)
#         summary += content

#     return summary


# def generate_overall_summary_from_summaries(file_summaries, stream_output=False):
#     """
#     Generates a clean, high-level summary and conclusion based on multiple file summaries.
    
#     Args:
#         file_summaries (list[str]): Individual summaries of each file.
#         stream_output (bool): Whether to stream the output.

#     Returns:
#         str: Project-wide summary and onboarding conclusion.
#     """

#     system_message = {
#         "role": "system",
#         "content": (
#             "You are a lead software architect helping onboard new developers. "
#             "Given summaries of each file in a project, write a:\n"
#             "- Concise, clear overall summary of the codebase\n"
#             "- Final conclusion or onboarding advice at the end\n"
#             "Avoid repeating file-level details and instead give a high-level perspective."
#         )
#     }

#     summaries_content = "\n\n---\n\n".join(file_summaries)

#     user_message = {
#         "role": "user",
#         "content": f"""
# Here are summaries of multiple files from a codebase:

# {summaries_content}

# ---

# Now generate:
# - A clean, concise overall summary of the project
# - A short conclusion to help onboard new developers
# """
#     }

#     response_stream = client.chat.completions.create(
#         model="meta-llama/llama-4-scout-17b-16e-instruct",
#         messages=[system_message, user_message],
#         temperature=0.3,
#         max_completion_tokens=1024*5,
#         top_p=1,
#         stream=True,
#         stop=None,
#     )

#     overall = ""
#     for chunk in response_stream:
#         content = chunk.choices[0].delta.content or ""
#         if stream_output:
#             print(content, end="", flush=True)
#         overall += content

#     return overall

# def ask_codebase_question(question, file_data_list, stream_output=False):
#     import os

#     system_message = {
#         "role": "system",
#         "content": (
#             "You are an AI coding assistant who can answer questions about the codebase. "
#             "Use the provided metadata to answer. Be concise and accurate."
#         )
#     }

#     # Compose metadata text
#     metadata_text = "\n".join([
#         f"File: {d['file']}\nImports: {d['imports']}\nFunctions: {d['functions']}\nClasses: {d['classes']}"
#         for d in file_data_list
#     ])

#     user_message = {
#         "role": "user",
#         "content": f"""
# Here is the codebase metadata:

# {metadata_text}

# Question: {question}
# """
#     }

#     response_stream = client.chat.completions.create(
#         model="meta-llama/llama-4-scout-17b-16e-instruct",
#         messages=[system_message, user_message],
#         temperature=0.3,
#         max_completion_tokens=1024*2,
#         top_p=1,
#         stream=True,
#         stop=None,
#     )

#     answer = ""
#     for chunk in response_stream:
#         content = chunk.choices[0].delta.content or ""
#         if stream_output:
#             print(content, end="", flush=True)
#         answer += content

#     return answer


import os
from dotenv import load_dotenv
from groq import Groq

# Load API key and initialize Groq client
load_dotenv()
client = Groq()

def generate_summary(file_data, stream_output=False):
    """
    Generates a clean, structured summary of a code file for architecture inspection and understanding.
    """
    system_message = {
        "role": "system",
        "content": (
            "You are a precise and efficient codebase inspector named PyInspector. "
            "Your job is to analyze Python code files and generate insightful structural summaries. "
            "Focus on purpose, architecture, and dependencies. Avoid redundant explanations."
        )
    }

    filename = os.path.basename(file_data.get('file', 'unknown'))

    user_content = f"""
You are given metadata from a Python file. Provide a structured and professional summary focusing on:

- File purpose
- Key components (major classes, functions)
- Notable logic or design patterns
- External/internal dependencies
- Any special usage notes or developer caveats

## File Name
{filename}

## Imports
{file_data.get('imports', 'None')}

## Functions
{file_data.get('functions', 'None')}

## Classes
{file_data.get('classes', 'None')}
"""

    user_message = {"role": "user", "content": user_content.strip()}

    response_stream = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[system_message, user_message],
        temperature=0.2,
        max_completion_tokens=1024 * 3,
        top_p=1,
        stream=True,
        stop=None,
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
    Generates a concise architecture-level summary and conclusion from file-level summaries.
    """
    system_message = {
        "role": "system",
        "content": (
            "You are PyInspector, a technical documentation agent tasked with analyzing entire codebases. "
            "Given summaries of each file, generate a high-level project summary. "
            "Focus on architecture, interdependencies, major components, and design philosophy. "
            "Avoid repeating file-level details. Conclude with a brief onboarding or usage remark."
        )
    }

    summaries_content = "\n\n---\n\n".join(file_summaries)

    user_message = {
        "role": "user",
        "content": f"""
You are given summaries of multiple Python code files from a single project.

{summaries_content}

---

Now generate:
- A concise architecture-level overview of the entire project
- Key components and patterns (if any)
- A final note that helps a developer quickly understand how to work with this codebase
"""
    }

    response_stream = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[system_message, user_message],
        temperature=0.2,
        max_completion_tokens=1024 * 5,
        top_p=1,
        stream=True,
        stop=None,
    )

    overall = ""
    for chunk in response_stream:
        content = chunk.choices[0].delta.content or ""
        if stream_output:
            print(content, end="", flush=True)
        overall += content

    return overall


def ask_codebase_question(question, file_data_list, stream_output=False):
    """
    Answers specific questions about a codebase based on structural metadata.
    """
    system_message = {
        "role": "system",
        "content": (
            "You are PyInspector, an expert codebase analysis assistant. "
            "You are answering questions based only on provided metadata from a Python codebase. "
            "Be concise, accurate, and focused on architecture and usage."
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
