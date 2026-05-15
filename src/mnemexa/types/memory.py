"""Pydantic models for the /v1/memory endpoints."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class MemoryStoreRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10_000)
    meta: dict[str, Any] = Field(default_factory=dict)


class DedupInfo(BaseModel):
    model_config = ConfigDict(extra="allow")
    action: str
    existing_id: Optional[int] = None


class TemporalInfo(BaseModel):
    model_config = ConfigDict(extra="allow")
    type: Optional[str] = None


class MemoryStoreResponse(BaseModel):
    model_config = ConfigDict(extra="allow")
    status: str
    memory_id: int
    workspace_id: int
    dedup: DedupInfo
    importance: int
    categories: list[str] = Field(default_factory=list)
    temporal: Optional[TemporalInfo] = None


class MemoryRetrieveRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1_000)
    top_k: int = Field(default=5, ge=1, le=50)
    min_score: float = Field(default=0.35, ge=0.0, le=1.0)


class MemoryItem(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: int
    text: str
    score: float
    similarity: float
    importance: int
    meta: dict[str, Any] = Field(default_factory=dict)


class MemoryRetrieveResponse(BaseModel):
    model_config = ConfigDict(extra="allow")
    memories: list[MemoryItem]
