"""Pydantic models for the /v1/status endpoint."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict


class StatusResponse(BaseModel):
    """Response shape from `GET /v1/status`.

    Lightweight diagnostic — returns the workspace identity behind the
    calling API key. Suspended and limit_reached workspaces still get a
    200 with `workspace_status` reflecting their real state so callers
    can self-diagnose.
    """

    model_config = ConfigDict(extra="allow")
    workspace_id: int
    workspace_name: str
    workspace_status: str
    plan_name: Optional[str] = None
    billing_cycle: Optional[str] = None
    api_key_id: int
    api_key_prefix: str
    healthy: bool
    server_time: str
