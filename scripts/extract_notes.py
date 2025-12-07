import os
from docx import Document 
from pptx import Presentation
import fitz   # PyMuPDF

# Base data directory
BASE_DIR = '../data'

# Output folder
OUTPUT_DIR = '../docs'
os.makedirs(OUTPUT_DIR, exist_ok=True)

def extract_pdf_text(path):
    text = ''
    try:
        doc = fitz.open(path)
        for page in doc:
            text += page.get_text()
    except Exception as e:
        print(f"[PDF ERROR] {path}: {e}")
    return text

def extract_docx_text(path):
    text = ''
    try:
        doc = Document(path)
        for para in doc.paragraphs:
            text += para.text + '\n'
    except Exception as e:
        print(f"[DOCX ERROR] {path}: {e}")
    return text

def extract_pptx_text(path):
    text = ''
    try:
        ppt = Presentation(path)
        for slide in ppt.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + '\n'
    except Exception as e:
        print(f"[PPTX ERROR] {path}: {e}")
    return text

def save_text(subject, file_name, content):
    # Create subject folder inside OUTPUT_DIR
    subject_dir = os.path.join(OUTPUT_DIR, subject)
    os.makedirs(subject_dir, exist_ok=True)

    # Use only base file name (no extension)
    base_name = os.path.splitext(file_name)[0]
    output_path = os.path.join(subject_dir, f'{base_name}.txt')

    with open(output_path, 'w', encoding='utf-8') as f:
        # Add filename and subject context at the top
        f.write(f"[SOURCE FILE]: {file_name}\n")
        f.write(f"[SUBJECT]: {subject}\n\n")
        f.write(content)

    print(f"✅ Saved: {output_path}")

def process_all():
    for subject in os.listdir(BASE_DIR):
        subject_path = os.path.join(BASE_DIR, subject)
        if not os.path.isdir(subject_path):
            continue

        for file in os.listdir(subject_path):
            file_path = os.path.join(subject_path, file)
            ext = os.path.splitext(file)[1].lower()

            content = ''
            if ext == '.pdf':
                content = extract_pdf_text(file_path)
            elif ext == '.docx':
                content = extract_docx_text(file_path)
            elif ext == '.pptx':
                content = extract_pptx_text(file_path)

            if content.strip():
                save_text(subject, file, content)
            else:
                print(f"[EMPTY/UNSUPPORTED] {file_path}")

if __name__ == "__main__":
    process_all()
