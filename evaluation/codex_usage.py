import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

parser = argparse.ArgumentParser(description="Show Codex session usage and duration")
parser.add_argument(
    "--codex-home",
    type=Path,
    default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")),
    help="Codex data directory (default: CODEX_HOME or ~/.codex)",
)
args = parser.parse_args()
data = json.load(sys.stdin)

sessions_dir = args.codex_home / "sessions"
log_files = list(sessions_dir.rglob("*.jsonl"))


def find_log(session_id):
    # Codex stores logs under sessions/YYYY/MM/DD/rollout-...-<id>.jsonl.
    # Also accept the older, flat <id>.jsonl layout.
    flat_log = sessions_dir / f"{session_id}.jsonl"
    if flat_log.is_file():
        return flat_log
    suffix = f"-{session_id}.jsonl"
    return next((path for path in log_files if path.name.endswith(suffix)), None)


def parse_date(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

def get_duration(session):
    session_id = session["sessionId"]

    log_file = find_log(session_id)
    if log_file is None:
        return "N/A"

    first = None
    last = None

    with open(log_file) as f:
        for line in f:
            try:
                event = json.loads(line)
                timestamp = event.get("timestamp")

                if not timestamp:
                    continue

                t = parse_date(timestamp)

                if first is None or t < first:
                    first = t

                if last is None or t > last:
                    last = t

            except (json.JSONDecodeError, ValueError):
                continue

    if first is None or last is None:
        return "N/A"

    elapsed = (last - first).total_seconds()

    return f"{elapsed / 60:.1f} min"


for s in data.get("sessions", []):
    print(
        f"Session: {s['sessionId']}\n"
        f"  Duration:      {get_duration(s)}\n"
        f"  Input tokens:  {s['inputTokens']:,}\n"
        f"  Output tokens: {s['outputTokens']:,}\n"
        f"  Cached tokens: {s['cacheReadTokens']:,}\n"
        f"  Total tokens:  {s['totalTokens']:,}\n"
        f"  Est. cost:     ${s['costUSD']:.6f}\n"
    )

# CODEX_HOME="/path/to/.codex" npx -y ccusage@latest codex session --json \
#   | python3 codex_usage.py --codex-home "/path/to/.codex"
