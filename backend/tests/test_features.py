import hashlib
import hmac
from unittest import mock

import pytest

from tests.test_communities import B, invite, join_member, make_community


def setup_two(login):
    o = login("o@x.com")
    make_community(o)
    m = join_member(login, o, "m@x.com")
    return o, m


def test_experiences_and_skills_are_idempotent(login):
    o, _ = setup_two(login)
    r = o.post(f"{B}/me/experiences", json={"title": "Engineer", "organization": "ACME", "start_date": "2020-01-01"})
    assert r.status_code == 201
    eid = r.get_json()["id"]
    assert o.post(f"{B}/me/experiences", json={"title": "x", "organization": "y", "start_date": "2020-05-01", "end_date": "2020-01-01"}).status_code == 422
    assert o.patch(f"{B}/me/experiences/{eid}", json={"title": "Senior"}).get_json()["title"] == "Senior"
    first = o.put(f"{B}/me/skills", json={"skills": ["Python", "python", "SQL"], "wants_to_learn": ["Rust"]}).get_json()
    again = o.put(f"{B}/me/skills", json={"skills": ["Python", "SQL"], "wants_to_learn": ["Rust"]}).get_json()
    assert first == again == {"skills": ["Python", "SQL"], "wants_to_learn": ["Rust"]}
    assert o.delete(f"{B}/me/experiences/{eid}").status_code == 204


def test_mentor_matching_is_explained_and_ranked(login):
    o, m = setup_two(login)
    o.patch(f"{B}/me", json={"city": "Tunis", "industry": "Tech", "open_to_mentor": True})
    o.put(f"{B}/me/skills", json={"skills": ["Python", "Docker", "SQL"]})
    far = join_member(login, o, "far@x.com")
    far.patch(f"{B}/me", json={"city": "Berlin", "industry": "Finance", "open_to_mentor": True})
    far.put(f"{B}/me/skills", json={"skills": ["Excel"]})
    m.patch(f"{B}/me", json={"city": "Tunis", "industry": "Tech"})
    m.put(f"{B}/me/skills", json={"wants_to_learn": ["Python", "SQL", "Docker"]})
    ranked = m.get(f"{B}/communities/club/mentors").get_json()
    assert [r["user"]["full_name"] for r in ranked][0] == "O"
    top = ranked[0]
    assert top["breakdown"] == {"skills": 50, "industry": 20, "city": 15, "cohort": 0} and top["score"] == 85
    assert "same city" in top["why"] and ranked[1]["score"] == 0


def test_mentorship_lifecycle(login):
    o, m = setup_two(login)
    o.patch(f"{B}/me", json={"open_to_mentor": True})
    oid = o.get(f"{B}/me").get_json()["id"]
    r = m.post(f"{B}/communities/club/mentorships", json={"mentor_id": oid, "topic": "Career advice"})
    assert r.status_code == 201
    mid = r.get_json()["id"]
    assert m.post(f"{B}/communities/club/mentorships", json={"mentor_id": oid, "topic": "Again please"}).status_code == 409
    assert m.patch(f"{B}/mentorships/{mid}", json={"status": "accepted"}).status_code == 403    # mentee can't accept
    assert o.patch(f"{B}/mentorships/{mid}", json={"status": "completed"}).status_code == 409   # not accepted yet
    assert o.patch(f"{B}/mentorships/{mid}", json={"status": "accepted"}).status_code == 200
    assert m.patch(f"{B}/mentorships/{mid}", json={"status": "completed"}).get_json()["status"] == "completed"
    assert len(o.get(f"{B}/me/mentorships").get_json()["as_mentor"]) == 1
    assert login("nobody@x.com").get(f"{B}/mentorships/{mid}").status_code == 404


def test_opportunities_crud_and_filters(login):
    o, m = setup_two(login)
    r = m.post(f"{B}/communities/club/opportunities", json={"title": "Backend intern", "company": "ACME", "type": "internship", "city": "Tunis", "apply_url": "https://acme.test/jobs"})
    assert r.status_code == 201
    oid = r.get_json()["id"]
    o.post(f"{B}/communities/club/opportunities", json={"title": "Remote dev", "company": "Z", "remote": True})
    assert m.get(f"{B}/communities/club/opportunities?type=internship").get_json()["total"] == 1
    assert m.get(f"{B}/communities/club/opportunities?remote=true").get_json()["total"] == 1
    other = join_member(login, o, "o2@x.com")
    assert other.delete(f"{B}/opportunities/{oid}").status_code == 403
    assert o.patch(f"{B}/opportunities/{oid}", json={"title": "Updated"}).status_code == 200    # owner may moderate
    assert m.delete(f"{B}/opportunities/{oid}").status_code == 204
    assert m.get(f"{B}/opportunities/{oid}").status_code == 404


def test_events_rsvp_idempotent_and_ics(login):
    o, m = setup_two(login)
    ev = {"title": "Reunion", "starts_at": "2027-03-01T18:00:00", "location": "Tunis, Lac 2"}
    assert m.post(f"{B}/communities/club/events", json=ev).status_code == 403          # members can't create
    eid = o.post(f"{B}/communities/club/events", json=ev).get_json()["id"]
    for _ in range(3):
        assert m.put(f"{B}/events/{eid}/rsvp", json={}).status_code == 200
    e = m.get(f"{B}/events/{eid}").get_json()
    assert e["going_count"] == 1 and e["my_rsvp"] == "going"
    ics = m.get(f"{B}/events/{eid}/calendar.ics")
    assert ics.mimetype == "text/calendar" and b"BEGIN:VEVENT" in ics.data and b"SUMMARY:Reunion" in ics.data
    assert m.delete(f"{B}/events/{eid}/rsvp").status_code == 204
    assert m.get(f"{B}/events/{eid}").get_json()["going_count"] == 0


def test_hateoas_links(login):
    o, _ = setup_two(login)
    c = o.get(f"{B}/communities/club").get_json()
    assert c["_links"]["members"]["href"] == f"{B}/communities/club/members"
    assert c["_links"]["join"]["method"] == "POST"
    members = o.get(f"{B}/communities/club/members").get_json()
    assert "self" in members["items"][0]["_links"]


def test_xml_content_negotiation(login, client):
    o, _ = setup_two(login)
    r = o.get(f"{B}/communities/club", headers={"Accept": "application/xml"})
    assert r.mimetype == "application/xml" and b"<slug>club</slug>" in r.data
    assert o.get(f"{B}/communities/club").mimetype == "application/json"
    assert o.get(f"{B}/communities/club", headers={"Accept": "*/*"}).mimetype == "application/json"


def test_api_keys_and_public_api(login, client):
    o, m = setup_two(login)
    o.post(f"{B}/communities/club/opportunities", json={"title": "Public job", "company": "ACME"})
    assert m.post(f"{B}/communities/club/api-keys", json={"name": "site"}).status_code == 403
    created = o.post(f"{B}/communities/club/api-keys", json={"name": "website", "scopes": ["read:opportunities"]}).get_json()
    key = created["key"]
    assert key.startswith("nw_")
    assert "key" not in o.get(f"{B}/communities/club/api-keys").get_json()[0]        # shown once only
    from models import ApiKey
    assert ApiKey.query.first().key_hash != key                                      # only the hash is stored
    pub = f"{B}/public/communities/club/opportunities"
    assert client.get(pub).status_code == 401
    assert client.get(pub, headers={"X-API-Key": "nw_wrong"}).status_code == 401
    assert client.get(pub, headers={"X-API-Key": key}).get_json()["total"] == 1
    assert client.get(f"{B}/public/communities/club/events", headers={"X-API-Key": key}).status_code == 403   # scope
    o.delete(f"{B}/communities/club/api-keys/{created['id']}")
    assert client.get(pub, headers={"X-API-Key": key}).status_code == 401           # revoked


def test_api_key_rate_limit_returns_429():
    from app import create_app
    from config import TestConfig
    from extensions import db

    class Limited(TestConfig):
        RATELIMIT_ENABLED = True
        PUBLIC_API_LIMIT = "3 per hour"
    app = create_app(Limited)
    with app.app_context():
        db.create_all()
        c = app.test_client()
        statuses = [c.get(f"{B}/public/communities/x/events", headers={"X-API-Key": "k"}).status_code for _ in range(5)]
        assert statuses[:3] == [401] * 3 and statuses[3:] == [429, 429]


def test_webhook_signature_is_verifiable(login, app):
    o, m = setup_two(login)
    hook = o.post(f"{B}/communities/club/webhooks", json={"url": "http://receiver.test/hook", "events": ["opportunity.created"]}).get_json()
    secret = hook["secret"]
    with mock.patch("services.webhooks.requests.post") as post:
        post.return_value.status_code = 200
        m.post(f"{B}/communities/club/opportunities", json={"title": "Hooked", "company": "ACME"})
        assert post.call_count == 1
        kw = post.call_args.kwargs
        ts, body, sig = kw["headers"]["X-Nestwork-Timestamp"], kw["data"], kw["headers"]["X-Nestwork-Signature"]
        expected = "sha256=" + hmac.new(secret.encode(), f"{ts}.{body}".encode(), hashlib.sha256).hexdigest()
        assert hmac.compare_digest(sig, expected)
        tampered = "sha256=" + hmac.new(secret.encode(), f"{ts}.{body}x".encode(), hashlib.sha256).hexdigest()
        assert sig != tampered
        # a webhook that is not subscribed to the event stays silent
        post.reset_mock()
        o.post(f"{B}/communities/club/events", json={"title": "E", "starts_at": "2027-01-01T10:00:00"})
        assert post.call_count == 0
        assert o.post(f"{B}/communities/club/webhooks/{hook['id']}/test").get_json()["response"] == 200


def test_member_verified_webhook_fires_on_vouch(login):
    o = login("o@x.com")
    make_community(o)
    o.post(f"{B}/communities/club/webhooks", json={"url": "http://r.test/h", "events": ["member.verified"]})
    with mock.patch("services.webhooks.requests.post") as post:
        post.return_value.status_code = 200
        join_member(login, o, "a@x.com")
        assert post.call_count == 1


def test_health_and_openapi(client):
    assert client.get("/health").get_json()["status"] == "ok"
    spec = client.get("/openapi.json").get_json()
    assert len([p for p in spec["paths"] if p.startswith("/api/v1")]) >= 40
    assert client.get("/nope").get_json()["code"] == 404
