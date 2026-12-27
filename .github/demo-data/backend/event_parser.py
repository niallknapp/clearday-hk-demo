"""Pure LCSD event parsing shared by the API and the Pages data refresh."""
from datetime import date, datetime
from html import unescape
import math
import re
from urllib.parse import urlsplit
from defusedxml import ElementTree as ET


def number(value):
    try:
        if value is None or isinstance(value, bool) or str(value).strip() == "":
            return None
        n = float(value)
        return n if math.isfinite(n) else None
    except (ValueError, TypeError):
        return None


def plain(value):
    return unescape(re.sub(r"<[^>]*>", " ", str(value or ""))).strip()


def safe_link(value):
    value = str(value or "").strip()
    try:
        parts = urlsplit(value)
    except ValueError:
        return None
    return value if parts.scheme in ("http", "https") and parts.hostname and not parts.username and not parts.password else None


def local_tag(tag):
    """Return an XML tag's local name, independent of its namespace."""
    return tag.rsplit("}", 1)[-1].lower()


def xml_root(raw, expected):
    # Forbid DTDs as well as entities and external references, even unused ones.
    root = ET.fromstring(raw, forbid_dtd=True, forbid_entities=True, forbid_external=True)
    if local_tag(root.tag) != expected:
        raise ValueError("Unexpected XML document root")
    return root


def fields(node):
    return {local_tag(child.tag): "".join(child.itertext()).strip() for child in node}


def children_named(node, name):
    return [child for child in node if local_tag(child.tag) == name]


def parse_event_dates(raw):
    root = xml_root(raw, "event_dates")
    result = {}
    for node in children_named(root, "event"):
        key = node.get("id")
        if not key:
            continue
        days = set(result.get(key, []))
        for item in children_named(node, "indate"):
            try:
                days.add(datetime.strptime((item.text or "").strip(), "%Y%m%d").date().isoformat())
            except ValueError:
                pass
        result[key] = sorted(days)
    return result


def parse_venues(raw):
    root = xml_root(raw, "venues")
    result = {}
    for node in children_named(root, "venue"):
        key, data = node.get("id"), fields(node)
        if not key:
            continue
        lat, lng = number(data.get("latitude")), number(data.get("longitude"))
        valid = lat is not None and lng is not None and -90 <= lat <= 90 and -180 <= lng <= 180
        result[key] = {"id": key, "en": data.get("venuee") or data.get("venue") or None,
                       "zh": data.get("venuec") or None, "lat": lat if valid else None,
                       "lng": lng if valid else None, "coordinatesStatus": "provider" if valid else "unknown"}
    return result


def parse_events(raw):
    root = xml_root(raw, "events")
    result = {}
    for node in children_named(root, "event"):
        key, data = node.get("id"), fields(node)
        if key and (data.get("titlee") or data.get("titlec")):
            # Duplicate IDs resolve deterministically to the last provider record.
            result[key] = data
    return result


CLOCK = re.compile(r"\b(\d{1,2})(?::(\d{2})\s*(a\.?m\.?|p\.?m\.?|noon)?|\s*(a\.?m\.?|p\.?m\.?|noon))\b", re.I)
FULL_DATE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")


def clock_times(text):
    result = []
    for match in CLOCK.finditer(text):
        hour, minute = int(match[1]), int(match[2] or 0)
        marker = (match[3] or match[4] or "").lower().replace(".", "")
        if marker:
            if not 1 <= hour <= 12:
                continue
            if marker in ("pm", "noon") and hour < 12:
                hour += 12
            elif marker == "am" and hour == 12:
                hour = 0
        if hour < 24 and minute < 60:
            result.append(f"{hour:02d}:{minute:02d}")
    return sorted(set(result))


def session_times(text, day):
    """Only bind simple single-date listings. Ranges/multi-date schedules stay unknown."""
    text = plain(text)
    dates = set()
    for match in FULL_DATE.finditer(text):
        try:
            dates.add(date(int(match[3]), int(match[2]), int(match[1])).isoformat())
        except ValueError:
            return []
    if len(dates) != 1 or day not in dates:
        return []
    # A hyphen/tilde between clock times may denote opening hours, not separate sessions.
    if re.search(r"\d\s*(?:am|pm)?\s*[-–—~]\s*\d", text, re.I):
        return []
    return clock_times(text)


def duration_minutes(text):
    text = plain(text).lower()
    if re.search(r"\d\s*(?:-|to)\s*\d", text):
        return None
    hours = re.search(r"(\d+(?:\.\d+)?)\s*hours?", text)
    minutes = re.search(r"(\d+)\s*min", text)
    if not hours and not minutes:
        return None
    return round((float(hours[1]) * 60 if hours else 0) + (int(minutes[1]) if minutes else 0))


CANCELLED = re.compile(r"\bcancel(?:led|ed|lation)\b|取消", re.I)
EXPLICIT_CANCEL_STATUS = {"cancel", "cancelled", "canceled", "cancellation", "取消", "已取消", "取消演出"}
CATEGORIES = {"inc4sc1": "music", "inc4sc4": "art", "inc6sc1": "art", "inc7sc3": "art", "inc4sc14": "workshop", "inc4sc10": "festival"}


def assemble_events(events, dates, venues, start, end, today, retrieved_at):
    result, excluded = [], {"cancelled": 0, "expired": 0, "outOfRange": 0}
    for key, data in events.items():
        all_dates = dates.get(key, [])
        # LCSD has no documented structured cancellation field. Only an exact
        # controlled value in its status field is actionable; title/remarks are
        # a review signal, never enough to silently remove a programme.
        provider_status = plain(data.get("status")).casefold().strip()
        cancelled = provider_status in EXPLICIT_CANCEL_STATUS
        review_required = not cancelled and bool(CANCELLED.search(" ".join(data.get(k, "") for k in ("titlee", "titlec", "remarke", "remarkc"))))
        if all_dates and all_dates[-1] < today.isoformat():
            excluded["expired"] += 1
            continue
        selected = [day for day in all_dates if start.isoformat() <= day <= end.isoformat() and day >= today.isoformat()]
        if not selected:
            excluded["outOfRange"] += 1
            continue
        venue = venues.get(data.get("venueid")) or {"id": data.get("venueid") or None, "en": None, "zh": None, "lat": None, "lng": None, "coordinatesStatus": "unknown"}
        date_text = plain(data.get("predatee")) or None
        sessions = []
        for day in selected:
            times = session_times(date_text or "", day) or [None]
            sessions.extend({"occurrenceId": f"lcsd:{key}:{day}:{time or 'unknown'}", "date": day,
                "startTime": time, "endTime": None, "timezone": "Asia/Hong_Kong",
                "timeStatus": "provider-text" if time else "unknown"} for time in times)
        if cancelled:
            excluded["cancelled"] += 1
        result.append({"id": "lcsd-" + key, "providerId": key, "sourceId": "lcsd-events",
            "en": plain(data.get("titlee")) or None, "zh": plain(data.get("titlec")) or None,
            "category": CATEGORIES.get(data.get("cat2", "").lower(), "culture"), "providerCategory": data.get("cat2") or data.get("cat1") or None,
            "venue": venue, "lat": venue["lat"], "lng": venue["lng"], "dates": selected, "sessions": sessions,
            "startDate": all_dates[0], "endDate": all_dates[-1], "dateText": date_text,
            "durationMinutes": duration_minutes(data.get("progtimee")), "durationText": plain(data.get("progtimee")) or None,
            "fee": None, "feeText": plain(data.get("pricee")) or None,
            "url": safe_link(data.get("urle") or data.get("urlc")), "ticketUrl": safe_link(data.get("tagenturle")),
            "summary": plain(data.get("desce"))[:500] or None, "reservation": None,
            "availability": "unknown", "cancelled": cancelled, "expired": False,
            "cancellationStatus": "cancelled" if cancelled else "review-required" if review_required else "not-reported",
            "cancellationEvidence": "provider-status" if cancelled else "ambiguous-provider-text" if review_required else None,
            "indoorOutdoor": "unknown", "confidence": "official-feed", "retrievedAt": retrieved_at,
            "providerUpdatedAt": data.get("submitdate") or None,
            "warnings": ["Dates are provider-published; admission and ticket availability are not verified."] + (["Cancellation wording appears in title or remarks; confirm with the organiser. It is not treated as a confirmed cancellation."] if review_required else [])})
        item = result[-1]
        # Keep programme and occurrence data even when its outbound link is unusable.
        original_url = data.get("urle") or data.get("urlc")
        if not item["url"] or not item["url"].lower().startswith("https://"):
            item["linkStatus"] = "unsafe" if original_url else "missing"
            item["url"] = None
        known_times = {session["startTime"] for session in sessions}
        only_time = next(iter(known_times)) if len(known_times) == 1 else None
        item.update({"title": item["en"] or item["zh"], "titleZh": item["zh"],
                     "venueDetails": item["venue"], "venue": venue["en"] or venue["zh"],
                     "source": "LCSD", "duration": item["durationMinutes"],
                     "sourceUrl": item["url"], "status": item["cancellationStatus"],
                     "startMinute": int(only_time[:2]) * 60 + int(only_time[3:]) if only_time else None})
    return sorted(result, key=lambda item: (item["dates"][0], item["id"])), excluded

