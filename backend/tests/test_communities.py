import pytest

B = "/api/v1"


def make_community(owner, slug="club", **kw):
    r = owner.post(f"{B}/communities", json={"name": "Robotics Club", "slug": slug, **kw})
    assert r.status_code == 201, r.get_json()
    return r.get_json()


def invite(owner, slug="club", **kw):
    return owner.post(f"{B}/communities/{slug}/invitations", json={"max_uses": 5, **kw}).get_json()["code"]


def join_member(login, owner, email, slug="club"):
    s = login(email)
    r = s.post(f"{B}/communities/{slug}/join", json={"invite_code": invite(owner, slug)})
    assert r.status_code == 201 and r.get_json()["status"] == "verified"
    return s


def test_create_community_makes_creator_owner(login):
    o = login("o@x.com")
    c = make_community(o)
    assert c["slug"] == "club" and c["member_count"] == 1
    me = o.get(f"{B}/communities/club/members/1").get_json()
    assert me["role"] == "owner" and me["status"] == "verified"
    assert o.post(f"{B}/communities", json={"name": "Dup", "slug": "club"}).status_code == 409


def test_validation_returns_422(login):
    o = login("o@x.com")
    r = o.post(f"{B}/communities", json={"slug": "Bad Slug!", "name": "x"})
    assert r.status_code == 422


def test_invite_code_verifies_immediately_and_limits_uses(login):
    o = login("o@x.com")
    make_community(o)
    code = o.post(f"{B}/communities/club/invitations", json={"max_uses": 1}).get_json()["code"]
    a, b = login("a@x.com"), login("b@x.com")
    assert a.post(f"{B}/communities/club/join", json={"invite_code": code}).get_json()["status"] == "verified"
    assert b.post(f"{B}/communities/club/join", json={"invite_code": code}).status_code == 400
    assert a.post(f"{B}/communities/club/join", json={}).status_code == 409


def test_vouching_needs_two_verified_members(login):
    o = login("o@x.com")
    make_community(o)
    v1, v2 = join_member(login, o, "v1@x.com"), join_member(login, o, "v2@x.com")
    p = login("p@x.com")
    assert p.post(f"{B}/communities/club/join", json={}).get_json()["status"] == "pending"
    pid = p.get(f"{B}/me").get_json()["id"]
    # a pending member cannot see the directory or vouch
    assert p.get(f"{B}/communities/club/members").status_code == 403
    assert v1.post(f"{B}/communities/club/members/{pid}/vouch").get_json()["status"] == "pending"
    assert v1.post(f"{B}/communities/club/members/{pid}/vouch").status_code == 409   # no double vouch
    assert v2.post(f"{B}/communities/club/members/{pid}/vouch").get_json()["status"] == "verified"
    assert p.get(f"{B}/communities/club/members").status_code == 200


def test_private_community_is_hidden_and_needs_code(login):
    o = login("o@x.com")
    make_community(o, visibility="private")
    out = login("out@x.com")
    assert out.get(f"{B}/communities/club").status_code == 404
    assert out.post(f"{B}/communities/club/join", json={}).status_code == 403
    assert out.get(f"{B}/communities").get_json()["total"] == 0


def test_tenant_isolation(login):
    """A member of community A cannot read anything of community B."""
    o1, o2 = login("o1@x.com"), login("o2@x.com")
    make_community(o1, "alpha")
    make_community(o2, "beta")
    o2.post(f"{B}/communities/beta/opportunities", json={"title": "Secret job", "company": "X"})
    for path in ("members", "opportunities", "events", "stats", "map", "mentors"):
        assert o1.get(f"{B}/communities/beta/{path}").status_code == 403, path
    assert o1.get(f"{B}/opportunities/1").status_code == 403


def test_roles_enforced(login):
    o = login("o@x.com")
    make_community(o)
    m = join_member(login, o, "m@x.com")
    assert m.post(f"{B}/communities/club/invitations", json={}).status_code == 403
    assert m.post(f"{B}/communities/club/cohorts", json={"label": "2022"}).status_code == 403
    assert m.delete(f"{B}/communities/club").status_code == 403
    mid = m.get(f"{B}/me").get_json()["id"]
    assert o.patch(f"{B}/communities/club/members/{mid}", json={"role": "admin"}).status_code == 200
    assert m.post(f"{B}/communities/club/cohorts", json={"label": "2022"}).status_code == 201
    # admin cannot delete the community or touch the owner
    assert m.delete(f"{B}/communities/club").status_code == 403
    assert m.patch(f"{B}/communities/club/members/1", json={"status": "suspended"}).status_code == 403
    assert o.delete(f"{B}/communities/club").status_code == 204


def test_directory_filters_and_pagination(login):
    o = login("o@x.com")
    make_community(o)
    for i in range(5):
        m = join_member(login, o, f"u{i}@x.com")
        m.patch(f"{B}/me", json={"full_name": f"User {i}", "city": "Tunis" if i < 3 else "Paris", "industry": "Tech"})
        m.put(f"{B}/me/skills", json={"skills": ["Python"] if i % 2 == 0 else ["Design"]})
    r = o.get(f"{B}/communities/club/members?city=Tunis").get_json()
    assert r["total"] == 3
    assert o.get(f"{B}/communities/club/members?skill=python").get_json()["total"] == 3
    page = o.get(f"{B}/communities/club/members?per_page=2&page=2").get_json()
    assert page["total"] == 6 and page["pages"] == 3 and len(page["items"]) == 2
    assert "prev" in page["_links"] and "next" in page["_links"]
    assert o.get(f"{B}/communities/club/members?q=user 4").get_json()["total"] == 1


def test_stats_and_map(login):
    o = login("o@x.com")
    make_community(o)
    o.patch(f"{B}/me", json={"city": "Tunis", "industry": "Tech"})
    m = join_member(login, o, "m@x.com")
    m.patch(f"{B}/me", json={"city": "Paris"})
    stats = o.get(f"{B}/communities/club/stats").get_json()
    assert stats["total_members"] == 2 and {c["city"] for c in stats["top_cities"]} == {"Tunis", "Paris"}
    pts = o.get(f"{B}/communities/club/map").get_json()["points"]
    assert {p["city"] for p in pts} == {"Tunis", "Paris"} and "email" not in str(pts)


def test_profile_visibility(login):
    o = login("o@x.com")
    make_community(o)
    m = join_member(login, o, "m@x.com")
    stranger = login("s@x.com")
    mid = m.get(f"{B}/me").get_json()["id"]
    assert o.get(f"{B}/users/{mid}").get_json()["visibility"] == "full"
    assert stranger.get(f"{B}/users/{mid}").get_json()["visibility"] == "limited"
    assert "email" not in o.get(f"{B}/users/{mid}").get_json()
