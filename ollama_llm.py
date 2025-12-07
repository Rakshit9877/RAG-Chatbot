import requests
import json
from typing import Optional, List, Sequence
from pydantic.v1 import Field
from llama_index.llms.custom import CustomLLM
from llama_index.llms.base import CompletionResponse, LLMMetadata, ChatMessage
from llama_index.core.llms.types import MessageRole

class OllamaLLM(CustomLLM):
    model_name: str = Field(default="mistral")
    base_url: str = Field(default="http://localhost:11434")
    temperature: float = Field(default=0.7)

    def complete(self, prompt: str, **kwargs) -> CompletionResponse:
        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model_name,
                "prompt": prompt,
                "temperature": self.temperature,
            },
            stream=True  # enable streaming to parse line-by-line
        )
        response.raise_for_status()

        # 🧠 Combine streaming JSON lines
        full_response = ""
        for line in response.iter_lines():
            if line:
                json_line = line.decode("utf-8")
                try:
                    partial = json.loads(json_line)
                    full_response += partial.get("response", "")
                except Exception as e:
                    print(f"[Ollama stream decode error]: {e} → {json_line}")

        return CompletionResponse(text=full_response)

    def stream_complete(self, prompt: str, **kwargs):
        raise NotImplementedError("stream_complete is not implemented for OllamaLLM.")

    def chat(self, messages: Sequence[ChatMessage], **kwargs) -> str:
        # Convert chat messages to a single prompt for Ollama
        prompt = "\n".join([
            f"{msg.role.value}: {msg.content}" 
            for msg in messages if msg.content
        ])
        
        response = self.complete(prompt, **kwargs)
        return response.text

    @property
    def metadata(self) -> LLMMetadata:
        """LLM metadata."""
        return LLMMetadata(
            context_window=8192,  # Mistral's context window
            num_output=512,
            model_name=self.model_name,
            is_chat_model=True,  # Important: mark as chat model
            is_function_calling_model=False
        )
