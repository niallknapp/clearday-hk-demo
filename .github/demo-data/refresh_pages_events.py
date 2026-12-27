"""Generate a bounded, dated official event snapshot for the public demo."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

from backend.event_parser import assemble_events, parse_event_dates, parse_events, parse_venues

SOURCE = "https://www.lcsd.gov.hk/datagovhk/event/"
FEEDS = (
    ("lcsd-events", "events.xml", parse_events),
    ("lcsd-dates", "eventDates.xml", parse_event_dates),
    ("lcsd-venues", "venues.xml", parse_venues),
)
MAX_XML = 24 * 1024 * 1024
MAX_SNAPSHOT = 8 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(spec):
    source_id, filename, parser = spec
    url = SOURCE + filename
    with build_opener(NoRedirect()).open(
        Request(url, headers={"User-Agent": "ClearDayHK-demo/1.0"}), timeout=20
    ) as response:
        body = response.read(MAX_XML + 1)
    if len(body) > MAX_XML:
        raise ValueError(f"{source_id} exceeded its size limit")
    parsed = parser(body)
    if not parsed:
        raise ValueError(f"{source_id} contained no usable records")
    return parsed, {"sourceId": source_id, "sourceUrl": url, "state": "cached",
                    "retrievedAt": datetime.now(timezone.utc).isoformat(), "ttlSeconds": 86400}


def snapshot():
    with ThreadPoolExecutor(max_workers=3) as executor:
        results = list(executor.map(fetch, FEEDS))
    sources = [source for _, source in results]
    retrieved = min(source["retrievedAt"] for source in sources)
    start = datetime.now(ZoneInfo("Asia/Hong_Kong")).date()
    end = start + timedelta(days=119)
    events, excluded = assemble_events(*(data for data, _ in results), start, end, start, retrieved)
    if not events:
        raise ValueError("Official programme and date data had no overlapping records")
    # Keep only fields consumed by the demo. This also avoids republishing descriptions.
    fields = {"sourceId", "confidence", "providerId", "linkStatus", "id", "title", "titleZh", "startDate", "endDate", "venue", "sourceUrl", "source",
              "status", "startMinute", "duration", "lat", "lng", "category", "dates", "sessions"}
    items = [{key: value for key, value in event.items() if key in fields} for event in events]
    return {"schemaVersion": "1.0", "start": start.isoformat(), "end": end.isoformat(),
            "timezone": "Asia/Hong_Kong", "state": "cached", "count": len(items),
            "items": items, "excluded": excluded, "sources": sources,
            "retrievedAt": retrieved, "ttlSeconds": 86400, "hktbNetworkEnabled": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = snapshot()
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    if len(body) > MAX_SNAPSHOT:
        raise SystemExit("Event snapshot exceeds its size limit")
    temp = args.output.with_suffix(".json.tmp")
    temp.write_bytes(body)
    temp.replace(args.output)
    print(f"LCSD records: {data['count']} for {data['start']} to {data['end']} ({len(body)} bytes)")
