"""Calendar titles should label Womens fixtures without changing identity."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import soccer_cal as s

tz = ZoneInfo("America/New_York")
now = datetime(2026, 12, 6, tzinfo=timezone.utc)
cfg = {"timezone": tz.key}
fx = s.Fixture("fifa.friendly.w", "International Friendly", "123",
               now + timedelta(days=1), "United States", "Spain")
men = s.Fixture("fifa.friendly", "International Friendly", "456",
                fx.start_utc, fx.home, fx.away)
prior = s._build_existing([
    "UID:original", "SUMMARY:United States vs Spain", "CATEGORIES:International Friendly",
    "X-SOCCERCAL-COMP:fifa.friendly.w", "X-SOCCERCAL-ESPN-ID:123",
    "DTSTART:20261205T000000Z", "SEQUENCE:5", "DESCRIPTION:User note: replay",
], tz)
blocks, _ = s.merge(cfg, [fx, men], {prior.uid: prior}, set(), tz, now, False)
by_title = {s._prop(b, "SUMMARY"): b for b in blocks}
assert set(by_title) == {"Women's: United States vs Spain", "United States vs Spain"}
w = by_title["Women's: United States vs Spain"]
assert s._prop(w, "UID") == prior.uid and s._prop(w, "SEQUENCE") == "6"
assert "User note: replay" in s._prop(w, "DESCRIPTION")
parsed = [s._build_existing(b, tz) for b in blocks]
again, stats = s.merge(cfg, [fx, men], {p.uid: p for p in parsed}, set(), tz, now, False)
assert again == blocks and stats.updated == 0
history, _ = s.merge(cfg, [], {prior.uid: prior}, set(), tz, now, False)
assert s._prop(history[0], "SUMMARY") == "Women's: United States vs Spain"
assert s._prop(history[0], "DTSTART") == s._prop(prior.lines, "DTSTART")
assert s._prop(history[0], "UID") == prior.uid
assert s._prop(history[0], "DESCRIPTION") == "User note: replay"
print("PASS: Women's labels; preserved history and notes; same UID after a date move; stable rerun")
