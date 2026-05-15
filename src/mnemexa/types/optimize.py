"""Pydantic models for the /v1/optimize endpoints."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict


class OptimizeHealthSignals(BaseModel):
    model_config = ConfigDict(extra="allow")
    total_memories: int
    stale_count: int
    stale_rate: float
    never_retrieved_count: int
    never_retrieved_rate: float
    duplicate_count: int
    duplicate_rate: float
    overlong_count: int
    overlong_rate: float
    optimized_count: int
    optimized_rate: float


class OptimizeTopIssue(BaseModel):
    model_config = ConfigDict(extra="allow")
    type: str
    count: int


class OptimizeHealthResponse(BaseModel):
    """Response shape from `GET /v1/optimize/health`.

    `quality_score` is an integer in `[0, 100]` derived from the signal rates.
    `signals` holds the underlying counts and ratios used to compute it.
    """

    model_config = ConfigDict(extra="allow")
    workspace_id: int
    quality_score: int
    signals: OptimizeHealthSignals
    open_recommendations: int
    last_run_at: Optional[str] = None
    top_issue_types: list[OptimizeTopIssue]
    window_days: int
