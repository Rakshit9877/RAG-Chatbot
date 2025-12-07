# Data Directory

This folder contains your raw course materials that will be processed by the RAG system.

## Structure

Organize your files by subject in subdirectories:

```
data/
├── Mathematics/
│   ├── lecture1.pdf
│   ├── notes.docx
│   └── exercises.pdf
├── Physics/
│   ├── thermodynamics.pdf
│   └── mechanics.pptx
├── Computer Science/
│   └── algorithms.docx
└── Handwritten/
    └── handwritten_notes.pdf
```

## Supported File Types

- **PDF** (`.pdf`)
- **Word Documents** (`.docx`)
- **PowerPoint** (`.pptx`)

## Processing

After adding your files:

1. Run the extraction script to convert documents to text:
   ```bash
   cd scripts
   python extract_notes.py
   cd ..
   ```

2. Build the index:
   ```bash
   python build_index.py
   ```

The extracted text will be saved in the `docs/` folder with the same subject structure.

## Note

Your actual data files are gitignored to protect your personal study materials. Only this README and the folder structure are tracked in Git.
