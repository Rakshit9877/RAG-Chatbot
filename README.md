# 🎓 Smart Study Assistant - AI-Powered RAG Chatbot

A personalized AI study companion powered by Mistral LLM and RAG (Retrieval-Augmented Generation) that answers questions from your course materials in a casual, Gen Z style with real-time streaming responses and voice input support.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.1.0-green.svg)
![LlamaIndex](https://img.shields.io/badge/LlamaIndex-0.9.48-orange.svg)
![Ollama](https://img.shields.io/badge/Ollama-Mistral-purple.svg)

## ✨ Features

- **🤖 Local AI Model**: Powered by Mistral LLM running locally via Ollama
- **📚 RAG Architecture**: Retrieves relevant context from your study materials before answering
- **💬 Real-time Streaming**: See responses generate in real-time
- **🎤 Voice Input**: Ask questions using your microphone
- **🌓 Dark Mode**: Beautiful dark/light theme support
- **💾 Session Memory**: Maintains conversation context throughout your study session
- **🔍 Source Citations**: Shows which documents were used to answer your question
- **🎨 Modern UI**: Clean, responsive interface built with TailwindCSS

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     User Interface                      │
│         (HTML + TailwindCSS + JavaScript)              │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                   Flask Backend                         │
│              (Session Management + API)                │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
┌────────▼────────┐    ┌────────▼─────────┐
│  Ollama LLM     │    │  Vector Index    │
│   (Mistral)     │    │ (RAG Storage)    │
└─────────────────┘    └──────────────────┘
         │                       │
         └───────────┬───────────┘
                     │
         ┌───────────▼────────────┐
         │  HuggingFace Embeddings│
         │   (intfloat/e5-small)  │
         └────────────────────────┘
```

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10+**
- **Ollama** - [Install Ollama](https://ollama.ai/)
- **Node.js & npm** (for TailwindCSS compilation)
- **Git**

## 🚀 Setup Instructions

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd personal-bot
```

### Step 2: Install Ollama and Download the Model

```bash
# Install Ollama from https://ollama.ai/

# Pull the Mistral model
ollama pull mistral

# Verify Ollama is running (should be on port 11434)
curl http://localhost:11434
```

### Step 3: Create Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv rag-env

# Activate virtual environment
# On macOS/Linux:
source rag-env/bin/activate

# On Windows:
# rag-env\Scripts\activate
```

### Step 4: Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your credentials
# - FLASK_SECRET_KEY: Generate a random secret key
# - AZURE_VISION_SUBSCRIPTION_KEY: Your Azure Vision API key (if using handwriting transcription)
# - AZURE_VISION_ENDPOINT: Your Azure Vision endpoint
```

**Note**: The `.env` file is gitignored and will not be committed. If you don't plan to use the handwriting transcription feature, you can leave the Azure credentials blank.

### Step 6: Install Node.js Dependencies (for TailwindCSS)

```bash
npm install
```

### Step 7: Prepare Your Study Materials

1. Place your course materials in the `data/` folder organized by subject:
   ```
   data/
   ├── Mathematics/
   │   ├── lecture1.pdf
   │   └── notes.docx
   ├── Physics/
   │   └── chapter1.pdf
   └── Computer Science/
       └── algorithms.pptx
   ```

2. Run the extraction script to convert documents to text:
   ```bash
   cd scripts
   python extract_notes.py
   cd ..
   ```
   
   This will create text files in the `docs/` folder organized by subject.

### Step 8: Build the Vector Index

```bash
python build_index.py
```

This will:
- Load all text files from `docs/`
- Create embeddings using HuggingFace's `intfloat/e5-small-v2` model
- Store the vector index in the `storage/` directory

**Note**: This only needs to be done once. The index will be loaded from storage on subsequent runs.

### Step 9: Compile TailwindCSS (Optional - for development)

If you want to modify the styles:

```bash
npm run build-css
```

This watches for changes and compiles `static/css/main.css` to `static/css/style.css`.

### Step 10: Run the Application

```bash
python app.py
```

The application will start on `http://127.0.0.1:8080`

Open your browser and navigate to `http://127.0.0.1:8080`

## 📖 Usage

1. **Ask Questions**: Type your question in the text box and press Enter or click the send button
2. **Voice Input**: Click the 🎤 microphone icon to ask questions via voice
3. **View Sources**: Scroll down to see which documents were referenced for the answer
4. **Dark Mode**: Toggle between light and dark themes using the moon/sun icon
5. **Language**: Select your preferred language from the dropdown (translation feature)

### Example Questions

- "What is the Pythagorean theorem?"
- "Explain Newton's laws of motion"
- "What are the key concepts in object-oriented programming?"
- "Summarize the main points from chapter 3"

## 🗂️ Project Structure

```
personal-bot/
├── app.py                      # Main Flask application
├── build_index.py              # Index creation script
├── ollama_llm.py              # Custom Ollama LLM wrapper
├── query_index.py             # CLI query interface (optional)
├── transcribe_handwritten.py  # Handwriting transcription utility
├── requirements.txt           # Python dependencies
├── package.json               # Node.js dependencies
├── .env                       # Environment variables (gitignored)
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── LICENSE                    # MIT License
├── README.md                  # Project documentation
├── data/                      # Raw course materials (PDF, DOCX, PPTX)
│   └── README.md             # Data folder instructions
├── docs/                      # Extracted text files
├── storage/                   # Vector index storage
├── scripts/
│   └── extract_notes.py      # Document extraction script
├── templates/
│   └── index.html            # Frontend HTML
├── static/
│   ├── css/                  # Stylesheets
│   └── js/
│       └── chat.js          # Frontend JavaScript
└── temp_images/              # Temporary image storage
```

## 🔧 Configuration

### Modify LLM Settings

Edit `app.py` or `build_index.py`:

```python
# Change model
llm = OllamaLLM(model_name="llama3", temperature=0.8)

# Change embedding model
embed_model = HuggingFaceEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"  # or "cuda" for GPU
)
```

### Adjust RAG Parameters

In `app.py`, modify the retrieval settings:

```python
retriever=index.as_retriever(
    similarity_top_k=3,  # Number of relevant chunks to retrieve
    streaming=True
)
```

### Change Server Port

In `app.py`, line 203:

```python
app.run(debug=True, host='127.0.0.1', port=8080)  # Change port here
```

## 🛠️ Troubleshooting

### Ollama Connection Error

```bash
# Make sure Ollama is running
ollama serve

# Check if Mistral is downloaded
ollama list
```

### Memory/Token Limit Errors

If you get memory buffer overflow errors:
- Reduce `similarity_top_k` in retriever settings
- Decrease `chunk_size` in service context
- Lower `token_limit` in ChatMemoryBuffer

### Embedding Model Download

The first run will download the embedding model (~80MB). Ensure you have internet connectivity.

### TailwindCSS Not Working

```bash
# Rebuild CSS
npm run build-css

# Or compile once without watching
npx tailwindcss -i ./static/css/main.css -o ./static/css/style.css
```

## 🔒 Security

**IMPORTANT**: This project uses a `.env` file to store sensitive credentials.

- ✅ **Never commit `.env` to Git** - It's already in `.gitignore`
- ✅ **Use `.env.example`** as a template for collaborators
- ✅ **Generate strong secrets** for `FLASK_SECRET_KEY`
- ✅ **Rotate Azure keys regularly** if using cloud services
- ⚠️ **Before pushing to GitHub**, verify no API keys are hardcoded in your files

To check for accidentally committed secrets:
```bash
# Check git status
git status

# Verify .env is ignored
git check-ignore .env
```

## 🚢 Deployment

To deploy this project to production:

1. **Replace Ollama with Cloud LLM** (OpenAI, Azure OpenAI, Anthropic)
2. **Use a production server** (Gunicorn, uWSGI)
3. **Deploy to cloud platform** (AWS, Azure, Heroku, Railway)
4. **Use environment variables** for API keys and secrets
5. **Consider using a vector database** (Pinecone, Weaviate) instead of local storage

See deployment guide in repository for detailed instructions.

## 🤝 Contributing

This is a personal project, but suggestions and improvements are welcome!

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **Ollama** for local LLM deployment
- **LlamaIndex** for RAG framework
- **HuggingFace** for embedding models
- **Flask** for web framework
- **TailwindCSS** for styling

## 📧 Contact

Created by Rakshit Jindal - feel free to reach out!

---

**Note**: This project is designed for educational purposes and personal study assistance. Make sure you have the rights to process any documents you add to the system.
