import pdfplumber

def load_cv(path):
    """Extract text from a PDF CV."""
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    if not text.strip():
        raise ValueError(f"Could not extract text from {path}. Is it a scanned image PDF?")
    return text.strip()