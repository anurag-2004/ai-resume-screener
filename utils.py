import fitz  # PyMuPDF
import os
import re


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file using PyMuPDF."""
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text.strip()


def extract_text_from_uploaded(uploaded_file) -> str:
    """Extract text from a Streamlit UploadedFile object (PDF or TXT)."""
    if uploaded_file.name.endswith(".pdf"):
        # Write to a temp file, then parse
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        text = extract_text_from_pdf(tmp_path)
        os.remove(tmp_path)
        return text
    elif uploaded_file.name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8")
    else:
        return ""


def infer_candidate_name(filename: str, text: str) -> str:
    """
    Try to infer candidate name from filename or first lines of resume.
    Falls back to filename without extension.
    """
    # Try from filename: John_Doe_Resume.pdf -> John Doe
    base = os.path.splitext(filename)[0]
    name_from_file = base.replace("_", " ").replace("-", " ").strip()

    # If filename looks like a real name (2-3 words, no numbers), use it
    words = name_from_file.split()
    if 2 <= len(words) <= 3 and all(w.isalpha() for w in words):
        return name_from_file

    # Try to extract from first 5 lines of the resume
    lines = [l.strip() for l in text.split("\n") if l.strip()][:5]
    for line in lines:
        # A name is usually 2-3 words, all alpha, no special chars
        if re.match(r'^[A-Za-z]+(?: [A-Za-z]+){1,2}$', line):
            return line

    return name_from_file  # Fallback


def clean_json_response(text: str) -> str:
    """Strip markdown code fences from LLM response if present."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()