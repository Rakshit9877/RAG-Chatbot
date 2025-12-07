# query_index.py

from llama_index import StorageContext, load_index_from_storage, ServiceContext
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from ollama_llm import OllamaLLM

# Step 1: Set up Ollama-based LLM
ollama_llm = OllamaLLM(model_name="mistral")  # You can also try "llama3" or "gemma"

# Step 2: Local embedding model (no OpenAI key needed)
embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Step 3: Create service context
service_context = ServiceContext.from_defaults(
    llm=ollama_llm,
    embed_model=embed_model
)

# Step 4: Load index from disk
storage_context = StorageContext.from_defaults(persist_dir="./storage")
index = load_index_from_storage(storage_context, service_context=service_context)

# ✅ Step 5: Create query engine with source nodes enabled
query_engine = index.as_query_engine(response_mode="compact", return_source=True)

# ✅ Step 6: CLI loop
print("🤖 Ollama RAG CLI is ready with source references! Type your question or 'exit' to quit.")

while True:
    query = input("\nAsk me anything → ")
    if query.strip().lower() in ["exit", "quit"]:
        print("👋 Exiting...")
        break

    response = query_engine.query(query)

    # 🧠 Show the main answer
    print(f"\n🤖: {response.response}\n")

    # 📚 Show file + subject from source metadata (from headers in your .txt files)
    if response.source_nodes:
        print("📎 Referenced Sources:")
        for i, node in enumerate(response.source_nodes, 1):
            metadata = node.metadata or {}
            # This assumes the metadata keys were added manually during indexing
            source = metadata.get("file_name", "Unknown File")
            subject = metadata.get("subject", "Unknown Subject")
            print(f"  {i}. 📄 {source} — 📘 {subject}")
