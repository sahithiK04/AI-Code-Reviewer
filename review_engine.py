# review_engine.py
"""
Review engine for AI Code Reviewer.
Uses openai.OpenAI client (openai>=1.0.0).
Provides: review_code, generate_unit_tests, analyze_complexity
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY not found. Add it to your .env or environment variables."
    )

# instantiate client
client = OpenAI(api_key=API_KEY)


def _call_chat(messages, model="gpt-3.5-turbo", max_tokens=2000, temperature=0.0):
    """
    Helper: call the OpenAI chat completions endpoint using the new SDK.
    Returns the assistant text (string) or raises Exception on error.
    """
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    # new SDK: resp.choices[0].message.content
    return resp.choices[0].message.content


def review_code(code: str, language: str = "python", model: str = "gpt-3.5-turbo"):
    """
    Produce a structured code review for the provided code string.
    """
    system = (
        "You are a senior software engineer and code reviewer. "
        "Given a code snippet or multiple files, produce a structured review with the following sections:\n"
        "1) SUMMARY: one-sentence summary of what the code does\n"
        "2) BUGS: list of bugs or incorrect behaviors (explicit, with line references if possible)\n"
        "3) SECURITY: potential security vulnerabilities\n"
        "4) PERFORMANCE: performance bottlenecks or complexity issues\n"
        "5) READABILITY & STYLE: suggestions to improve readability and maintainability\n"
        "6) FIXES: for each important issue, propose a minimal code patch or corrected snippet (use code fences)\n"
        "7) UNIT TESTS: provide pytest-style unit tests that cover the main behavior and edge cases\n"
        "Output must be clearly labeled with these section headings."
    )

    user = f"Language: {language}\n\nCode:\n```\n{code}\n```"
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        return _call_chat(messages, model=model, max_tokens=2500, temperature=0.0)
    except Exception as e:
        return f"Error while calling OpenAI API: {e}"


def generate_unit_tests(code: str, language: str = "python", model: str = "gpt-3.5-turbo"):
    """
    Generate pytest-style unit tests for the provided code.
    Returns a string containing the tests (preferably inside code fences).
    """
    system = (
        "You are an expert test engineer. Given the code, write pytest tests that assert correct behavior and edge cases. "
        "Provide code only inside code fences, and include fixtures if needed."
    )
    user = f"Language: {language}\nCode:\n```\n{code}\n```"
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        return _call_chat(messages, model=model, max_tokens=1500, temperature=0.0)
    except Exception as e:
        return f"Error while calling OpenAI API: {e}"


def analyze_complexity(code: str, language: str = "python", model: str = "gpt-3.5-turbo"):
    """
    Analyze time and space complexity for the given code.
    """
    system = (
        "You are an expert algorithm engineer. Analyze the time and space complexity of the provided code. "
        "Explain step-by-step how you arrived at the Big-O for time and space. Use common-case and worst-case where applicable."
    )
    user = f"Language: {language}\nCode:\n```\n{code}\n```"
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        return _call_chat(messages, model=model, max_tokens=1200, temperature=0.0)
    except Exception as e:
        return f"Error while calling OpenAI API: {e}"
