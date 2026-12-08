"""Backend logic: reading sources and talking to Gemini. No Streamlit here."""
import io

import requests
from bs4 import BeautifulSoup
from docx import Document
from google import genai
from google.genai import types
from pypdf import PdfReader

MAX_CHARS = 600_000  # keeps requests inside the free tier limits


def read_file(name, data):
    """Return plain text from PDF, DOCX, TXT or MD bytes."""
    name = name.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    return data.decode("utf-8", errors="ignore")


def read_url(url):
    """Download a web page and return its readable text."""
    r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)


def build_context(sources):
    """Join all sources into one labelled block of text."""
    parts, total = [], 0
    for i, (name, text) in enumerate(sources.items(), 1):
        chunk = f"[Source {i}: {name}]\n{text}\n"
        total += len(chunk)
        if total > MAX_CHARS:
            break
        parts.append(chunk)
    return "\n".join(parts)


def ask_gemini(api_key, model, sources, prompt, history=None):
    """Ask Gemini a question grounded only in the given sources."""
    client = genai.Client(api_key=api_key)
    system = (
        "You are a research assistant like NotebookLM. Answer ONLY using the "
        "sources below. Cite sources like [Source 1]. If the answer is not in "
        "the sources, say so.\n\n" + build_context(sources)
    )
    contents = []
    for m in history or []:
        role = "user" if m["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=m["content"])]))
    contents.append(types.Content(role="user", parts=[types.Part(text=prompt)]))
    resp = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=system),
    )
    return resp.text
