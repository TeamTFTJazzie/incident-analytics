"""Generates incident analytics from stored log data."""
import logging
from analyzer.database import LogDatabase
from analyzer.models import IncidentSummary, DailyTrend

logger = logging.getLogger(__name__)


class AnalyticsEngine:
    def __init__(self, db: LogDatabase):
        self.db = db

    def top_failing_endpoints(self, limit: int = 10) -> list[IncidentSummary]:
        rows = self.db.query("""
            SELECT endpoint, COUNT(*) AS total_requests,
                SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS error_count,
                ROUND(SUM(CASE WHEN status_code >= 400 THEN 1.0 ELSE 0 END)
                    / COUNT(*) * 100, 2) AS error_rate,
                ROUND(AVG(response_time_ms), 0) AS avg_ms
            FROM log_entries GROUP BY endpoint
            HAVING error_count > 0 ORDER BY error_rate DESC LIMIT ?
        """, (limit,))
        results = []
        for row in rows:
            p95 = self._calculate_p95(row["endpoint"])
            results.append(IncidentSummary(
                endpoint=row["endpoint"], total_requests=row["total_requests"],
                error_count=row["error_count"], error_rate=row["error_rate"],
                avg_response_ms=row["avg_ms"], p95_response_ms=p95,
            ))
        return results

    def _calculate_p95(self, endpoint: str) -> float:
        rows = self.db.query("""
            SELECT response_time_ms FROM log_entries
            WHERE endpoint = ? ORDER BY response_time_ms ASC
        """, (endpoint,))
        times = [r["response_time_ms"] for r in rows]
        if not times:
            return 0.0
        idx = int(len(times) * 0.95)
        return float(times[min(idx, len(times) - 1)])

    def daily_error_trends(self) -> list[DailyTrend]:
        rows = self.db.query("""
            SELECT date_only, COUNT(*) AS total,
                SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS errors,
                ROUND(SUM(CASE WHEN status_code >= 400 THEN 1.0 ELSE 0 END)
                    / COUNT(*) * 100, 2) AS error_rate
            FROM log_entries GROUP BY date_only ORDER BY date_only
        """)
        return [DailyTrend(date=r["date_only"], total_requests=r["total"],
                           error_count=r["errors"], error_rate=r["error_rate"])
                for r in rows]

    def status_code_breakdown(self) -> list[dict]:
        rows = self.db.query("""
            SELECT status_code, COUNT(*) AS count
            FROM log_entries GROUP BY status_code ORDER BY count DESC
        """)
        return [{"status_code": r["status_code"], "count": r["count"]} for r in rows]

    def slowest_endpoints(self, limit: int = 5) -> list[dict]:
        rows = self.db.query("""
            SELECT endpoint, ROUND(AVG(response_time_ms), 0) AS avg_ms,
                MAX(response_time_ms) AS max_ms, COUNT(*) AS request_count
            FROM log_entries GROUP BY endpoint ORDER BY avg_ms DESC LIMIT ?
        """, (limit,))
        return [dict(r) for r in rows]

    def generate_full_report(self) -> dict:
        total_rows = self.db.query("SELECT COUNT(*) AS cnt FROM log_entries")
        total = total_rows[0]["cnt"] if total_rows else 0
        return {
            "total_log_entries": total,
            "top_failing_endpoints": [
                {"endpoint": s.endpoint, "requests": s.total_requests,
                 "errors": s.error_count, "error_rate_%": s.error_rate,
                 "avg_ms": s.avg_response_ms, "p95_ms": s.p95_response_ms}
                for s in self.top_failing_endpoints()
            ],
            "daily_trends": [
                {"date": t.date, "requests": t.total_requests,
                 "errors": t.error_count, "error_rate_%": t.error_rate}
                for t in self.daily_error_trends()
            ],
            "status_breakdown": self.status_code_breakdown(),
            "slowest_endpoints": self.slowest_endpoints(),
        }
