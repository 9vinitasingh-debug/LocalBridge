from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class ModelSearch(BaseModel):
    query: Optional[str] = None
    task: Optional[str] = None
    limit: int = 20


class ModelInstall(BaseModel):
    name: str
    source: str
    repo_id: Optional[str] = None
    filename: Optional[str] = None
    download_url: Optional[str] = None
    model_type: str


class ModelOut(BaseModel):
    id: int
    name: str
    source: str
    repo_id: Optional[str] = None
    model_type: str
    supports_image: bool
    status: str
    progress: int
    local_path: Optional[str] = None
    port: Optional[int] = None

    class Config:
        from_attributes = True


class ServeRequest(BaseModel):
    model_id: int
    ctx_size: int = 4096
    n_gpu_layers: int = 0
    port: Optional[int] = None


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False


class CompletionRequest(BaseModel):
    model: str
    prompt: str
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False


class AnthropicMessage(BaseModel):
    role: str
    content: str


class AnthropicMessagesRequest(BaseModel):
    model: str
    messages: List[AnthropicMessage]
    max_tokens: int
    temperature: Optional[float] = 0.7
    stream: Optional[bool] = False


class GeminiGenerateContentRequest(BaseModel):
    contents: List[dict]
    generationConfig: Optional[dict] = None

