"""Dataclasses for structured log data."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class LogEntry:
    """One parsed log line."""
    timestamp: datetime
    level: str
    endpoint: str
    status_code: int
    response_time_ms: int
    raw_line: str


@dataclass
class IncidentSummary:
    """Aggregated incident data for a specific endpoint."""
    endpoint: str
    total_requests: int
    error_count: int
    error_rate: float
    avg_response_ms: float
    p95_response_ms: float


@dataclass
class DailyTrend:
    """Error counts per day."""
    date: str
    total_requests: int
    error_count: int
    error_rate: float
