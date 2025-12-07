import os
import requests
import json
from typing import Optional, List, Any, Iterator
from llama_index import (
    SimpleDirectoryReader,
    VectorStoreIndex,
    StorageContext,
    load_index_from_storage,
    ServiceContext,
)
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms import CustomLLM
from llama_index.llms.base import ChatMessage, CompletionResponse
from llama_index.core.llms.types import MessageRole, LLMMetadata, CompletionResponseGen
from llama_index.callbacks import CallbackManager
from llama_index.bridge.pydantic import Field, PrivateAttr

class OllamaLLM(CustomLLM):
    """Custom LLM wrapper for Ollama"""
    
    model_name: str = Field(default="mistral")
    temperature: float = Field(default=0.7)
    _api_url: str = PrivateAttr(default="http://localhost:11434/api/generate")

    class Config:
        arbitrary_types_allowed = True

    def __init__(
        self, 
        model_name: str = "mistral",
        temperature: float = 0.7,
        callback_manager: Optional[CallbackManager] = None,
    ) -> None:
        super().__init__(
            model_name=model_name,
            temperature=temperature,
            callback_manager=callback_manager
        )

    @property
    def metadata(self) -> LLMMetadata:
        """LLM metadata."""
        return LLMMetadata(
            model_name=self.model_name,
            context_window=8192,  # Assuming default context size
            num_output=512,  # Assuming default max tokens
            is_chat_model=True
        )

    def complete(self, prompt: str, **kwargs: Any) -> CompletionResponse:
        """Complete the prompt."""
        try:
            response = requests.post(
                self._api_url,
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "temperature": self.temperature,
                    "stream": False,
                },
                timeout=60
            )
            response.raise_for_status()
            return CompletionResponse(text=response.json()["response"])
        except requests.exceptions.RequestException as e:
            raise ValueError(f"Error communicating with Ollama: {str(e)}")

    def stream_complete(self, prompt: str, **kwargs: Any) -> CompletionResponseGen:
        """Stream the response for the given prompt."""
        print("🤔 Thinking...", flush=True)  # Add thinking indicator
        
        response = requests.post(
            self._api_url,
            json={
                "model": self.model_name,
                "prompt": prompt,
                "temperature": self.temperature,
                "stream": True,
            },
            stream=True
        )
        response.raise_for_status()

        def gen() -> Iterator[CompletionResponse]:
            collected_response = ""
            for line in response.iter_lines():
                if not line:
                    continue
                
                try:
                    chunk = json.loads(line.decode('utf-8'))
                    if "response" in chunk:
                        delta = chunk["response"]
                        collected_response += delta
                        # Print each chunk as it arrives
                        print(delta, end="", flush=True)
                        yield CompletionResponse(
                            text=collected_response,  # Send full text
                            delta=delta  # Send just the new part
                        )
                except json.JSONDecodeError:
                    continue
            print("\n✨ Done!", flush=True)  # Indicate completion

        return gen()

    def chat(self, messages: List[ChatMessage], **kwargs: Any) -> str:
        # Convert chat messages to a single prompt for Ollama
        prompt = ""
        for message in messages:
            if message.role == MessageRole.USER:
                prompt += f"User: {message.content}\n"
            elif message.role == MessageRole.ASSISTANT:
                prompt += f"Assistant: {message.content}\n"
            else:
                prompt += f"{message.content}\n"
        
        completion = self.complete(prompt)
        return completion.text

# ✅ Set embedding model
embed_model = HuggingFaceEmbedding(
    model_name="intfloat/e5-small-v2",
    device="cpu"
)

DOCS_DIR = "docs"
INDEX_DIR = "storage"

def build_or_load_index():
    # Initialize the LLM
    llm = OllamaLLM(model_name="mistral")
    service_context = ServiceContext.from_defaults(embed_model=embed_model, llm=llm)

    if os.path.exists(INDEX_DIR):
        print("🔁 Loading existing index...")
        storage_context = StorageContext.from_defaults(persist_dir=INDEX_DIR)
        index = load_index_from_storage(storage_context, service_context=service_context)
    else:
        print("📄 Creating new index from nested docs/ folders...")
        documents = SimpleDirectoryReader(
            input_dir=DOCS_DIR,
            recursive=True,
            required_exts=[".txt"]
        ).load_data()

        index = VectorStoreIndex.from_documents(documents, service_context=service_context)
        index.storage_context.persist(persist_dir=INDEX_DIR)

    return index


if __name__ == "__main__":
    index = build_or_load_index()
    print("✅ Index is ready!")