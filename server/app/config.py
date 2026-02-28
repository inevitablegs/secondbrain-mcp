"""
Application configuration via environment variables.

Loads .env from the monorepo root and exposes a typed ``Settings`` singleton.
Provider abstraction (Ollama / HuggingFace) is handled here so every module
can call ``settings.get_embeddings()`` / ``settings.get_llm()`` without
caring about the backend.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, List

from dotenv import load_dotenv

# Walk up to monorepo root to find .env
_project_root = Path(__file__).resolve().parent.parent.parent  # secondbrain-mcp/
_env_path = _project_root / ".env"
if _env_path.exists():
    load_dotenv(_env_path)
# Also try server-local .env
_server_env = Path(__file__).resolve().parent.parent / ".env"
if _server_env.exists():
    load_dotenv(_server_env, override=True)

logger = logging.getLogger(__name__)


class Settings:
    """Typed application settings from environment."""

    # Inference
    INFERENCE_PROVIDER: str = os.getenv("INFERENCE_PROVIDER", "ollama")

    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_EMBED_MODEL: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text:v1.5")
    OLLAMA_LLM_MODEL: str = os.getenv("OLLAMA_LLM_MODEL", "llama3.1:8b")

    HF_TOKEN: str = os.getenv("HF_TOKEN", "")
    HF_EMBED_MODEL: str = os.getenv("HF_EMBED_MODEL", "sentence-transformers/all-mpnet-base-v2")
    HF_LLM_MODEL: str = os.getenv("HF_LLM_MODEL", "meta-llama/Llama-3.1-8B-Instruct")

    # API keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")
    EXA_API_KEY: str = os.getenv("EXA_API_KEY", "")
    SERPER_API_KEY: str = os.getenv("SERPER_API_KEY", "")

    # Paths
    STORAGE_PATH: Path = Path(os.getenv("STORAGE_PATH", str(_project_root / "storage")))
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", str(STORAGE_PATH / "vector_db"))
    GRAPH_PERSIST_DIR: str = os.getenv("GRAPH_PERSIST_DIR", str(STORAGE_PATH / "graph_db"))
    MARKDOWN_STORE_DIR: str = os.getenv("MARKDOWN_STORE_DIR", str(STORAGE_PATH / "markdown"))
    BLOB_STORE_DIR: str = os.getenv("BLOB_STORE_DIR", str(STORAGE_PATH / "documents"))

    # Server
    SERVER_HOST: str = os.getenv("SERVER_HOST", "0.0.0.0")
    SERVER_PORT: int = int(os.getenv("SERVER_PORT", "8000"))
    MCP_HTTP_PORT: int = int(os.getenv("MCP_HTTP_PORT", "8765"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Gmail
    GMAIL_CREDENTIALS_PATH: str = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
    GMAIL_TOKEN_PATH: str = os.getenv("GMAIL_TOKEN_PATH", "token.json")

    # Embedding constants
    EMBEDDING_MAX_CHARS: int = 2000
    EMBEDDING_MAX_TOKENS: int = 1500
    SIMILARITY_THRESHOLD: float = 0.50
    MAX_SIMILAR_EDGES: int = 5

    def get_embeddings(self) -> Any:
        """Return a LangChain-compatible embedding client based on provider."""
        provider = self.INFERENCE_PROVIDER.lower()
        if provider == "ollama":
            from langchain_community.embeddings import OllamaEmbeddings
            return OllamaEmbeddings(
                base_url=self.OLLAMA_BASE_URL,
                model=self.OLLAMA_EMBED_MODEL,
            )
        elif provider == "huggingface":
            from huggingface_hub import InferenceClient

            class _HFEmbeddings:
                def __init__(self, token: str, model: str):
                    self._client = InferenceClient(token=token)
                    self._model = model

                def embed_documents(self, texts: List[str]) -> List[List[float]]:
                    results = []
                    for text in texts:
                        vec = self._client.feature_extraction(text, model=self._model)
                        if hasattr(vec, "tolist"):
                            vec = vec.tolist()
                        if isinstance(vec, list) and vec and isinstance(vec[0], list):
                            vec = vec[0]
                        results.append(vec)
                    return results

                def embed_query(self, text: str) -> List[float]:
                    return self.embed_documents([text])[0]

            return _HFEmbeddings(token=self.HF_TOKEN, model=self.HF_EMBED_MODEL)
        else:
            raise ValueError(f"Unknown INFERENCE_PROVIDER: {provider}")

    def get_llm(self) -> Any:
        """Return a LangChain-compatible LLM based on provider."""
        provider = self.INFERENCE_PROVIDER.lower()
        if provider == "ollama":
            from langchain_community.llms import Ollama
            return Ollama(
                base_url=self.OLLAMA_BASE_URL,
                model=self.OLLAMA_LLM_MODEL,
            )
        elif provider == "huggingface":
            from langchain_community.llms import HuggingFaceHub
            return HuggingFaceHub(
                repo_id=self.HF_LLM_MODEL,
                huggingfacehub_api_token=self.HF_TOKEN,
            )
        else:
            raise ValueError(f"Unknown INFERENCE_PROVIDER: {provider}")

    def check_inference_ready(self) -> dict:
        """Check infrastructure connectivity and return status dict."""
        provider = self.INFERENCE_PROVIDER.lower()
        status = {"provider": provider, "ready": False, "models": []}
        if provider == "ollama":
            import urllib.request
            try:
                resp = urllib.request.urlopen(f"{self.OLLAMA_BASE_URL}/api/tags", timeout=5)
                data = __import__("json").loads(resp.read())
                status["models"] = [m["name"] for m in data.get("models", [])]
                status["ready"] = True
            except Exception:
                pass
        elif provider == "huggingface":
            status["ready"] = bool(self.HF_TOKEN)
            status["models"] = [self.HF_EMBED_MODEL, self.HF_LLM_MODEL]
        return status


settings = Settings()
