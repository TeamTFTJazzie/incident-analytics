"""Command-line interface. Usage: python main.py --file production.log"""
import argparse
import json
import logging
from analyzer.parser import parse_file
from analyzer.database import LogDatabase
from analyzer.analytics import AnalyticsEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Incident Analytics — Parse logs and generate reports")
    parser.add_argument("--file", "-f", required=True, help="Path to log file")
    parser.add_argument("--db", default="incidents.db", help="SQLite DB file")
    parser.add_argument("--output", "-o", choices=["text", "json"], default="text")
    args = parser.parse_args()

    entries = parse_file(args.file)
    if not entries:
        print("No valid log entries found.")
        return

    db = LogDatabase(db_path=args.db)
    db.insert_entries(entries)

    engine = AnalyticsEngine(db)
    report = engine.generate_full_report()

    if args.output == "json":
        print(json.dumps(report, indent=2))
    else:
        _print_text_report(report)

    db.close()


def _print_text_report(report: dict):
    print("\n" + "=" * 60)
    print("  INCIDENT ANALYTICS REPORT")
    print("=" * 60)
    print(f"\nTotal log entries: {report['total_log_entries']}")

    print("\n--- TOP FAILING ENDPOINTS ---")
    for ep in report["top_failing_endpoints"]:
        print(f"  {ep['endpoint']:<30} Errors: {ep['errors']}/{ep['requests']} "
              f"({ep['error_rate_%']}%)  p95: {ep['p95_ms']}ms")

    print("\n--- DAILY TRENDS ---")
    for day in report["daily_trends"]:
        bar = "#" * int(day["error_rate_%"] / 2)
        print(f"  {day['date']}  Errors: {day['errors']}/{day['requests']} "
              f"({day['error_rate_%']}%) {bar}")

    print("\n--- STATUS CODE BREAKDOWN ---")
    for sc in report["status_breakdown"]:
        print(f"  {sc['status_code']}: {sc['count']} requests")

    print("\n--- SLOWEST ENDPOINTS ---")
    for ep in report["slowest_endpoints"]:
        print(f"  {ep['endpoint']:<30} avg: {ep['avg_ms']}ms  max: {ep['max_ms']}ms")

    print("\n" + "=" * 60)
