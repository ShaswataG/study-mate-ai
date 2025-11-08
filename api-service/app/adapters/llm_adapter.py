# api-service/app/adapters/llm_adapter.py

from abc import ABC, abstractmethod
from typing import Dict, Any

class LLMResult:
    """Wraps response from LLM provider."""
    def __init__(self, answer: str, meta: Dict[str, Any]):
        self.answer = answer
        self.meta = meta

class LLMProvider(ABC):
    """Abstract interface for LLM provider."""
    
    @abstractmethod
    async def generate(self, prompt: str, **options) -> LLMResult:
        """Generate answer for given prompt and return answer + metadata."""
        pass

# Example stub implementation
class OpenAILLMProvider(LLMProvider):
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    async def generate(self, prompt: str, **options) -> LLMResult:
        # TODO: call provider API, return LLMResult(answer, meta)
        return LLMResult(answer="", meta={})
