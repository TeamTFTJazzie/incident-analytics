"""Extracts structured data from raw log lines using regex."""
import re
import logging
from datetime import datetime
from typing import Optional
from analyzer.models import LogEntry

logger = logging.getLogger(__name__)

LOG_PATTERN = re.compile(
    r"\[(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\]\s+"
    r"(?P<level>[A-Z]+)\s+"
    r"(?P<endpoint>\S+)\s+"
    r"(?P<status>\d{3})\s+"
    r"(?P<ms>\d+)ms"
)


def parse_line(line: str) -> Optional[LogEntry]:
    """Parse a single log line. Returns None if format doesn't match."""
    match = LOG_PATTERN.search(line)
    if not match:
        return None
    groups = match.groupdict()
    try:
        return LogEntry(
            timestamp=datetime.strptime(groups["timestamp"], "%Y-%m-%d %H:%M:%S"),
            level=groups["level"],
            endpoint=groups["endpoint"],
            status_code=int(groups["status"]),
            response_time_ms=int(groups["ms"]),
            raw_line=line.strip(),
        )
    except (ValueError, KeyError) as e:
        logger.warning("Failed to parse: %s | %s", line.strip(), e)
        return None


def parse_file(filepath: str) -> list[LogEntry]:
    """Parse an entire log file. Skips non-matching lines."""
    entries = []
    skipped = 0
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            entry = parse_line(line)
            if entry:
                entries.append(entry)
            else:
                skipped += 1
    logger.info("Parsed %s: %d entries, %d skipped", filepath, len(entries), skipped)
    return entries
