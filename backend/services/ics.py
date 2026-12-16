"""Minimal iCalendar (RFC 5545) export."""
from datetime import timedelta


def _fmt(dt):
    return dt.strftime("%Y%m%dT%H%M%SZ")


def _esc(s):
    bs = chr(92)
    return (s or "").replace(bs, bs + bs).replace(";", bs + ";").replace(",", bs + ",").replace("\n", bs + "n")


def event_to_ics(event) -> str:
    end = event.ends_at or event.starts_at + timedelta(hours=1)
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Nestwork//EN", "CALSCALE:GREGORIAN", "BEGIN:VEVENT",
             f"UID:event-{event.id}@nestwork", f"DTSTAMP:{_fmt(event.created_at)}",
             f"DTSTART:{_fmt(event.starts_at)}", f"DTEND:{_fmt(end)}", f"SUMMARY:{_esc(event.title)}",
             f"DESCRIPTION:{_esc(event.description)}", f"LOCATION:{_esc(event.location or event.online_url)}"]
    if event.online_url:
        lines.append(f"URL:{event.online_url}")
    lines += ["END:VEVENT", "END:VCALENDAR"]
    return "\r\n".join(lines) + "\r\n"
