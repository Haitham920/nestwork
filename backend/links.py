"""HATEOAS: every representation tells the client what it can do next (Chapter 2)."""
from flask import url_for


def _l(endpoint, method="GET", **kw):
    return {"href": url_for(endpoint, **kw), "method": method}


def community_links(c):
    s = c.slug
    return {
        "self": _l("communities.CommunityDetail", slug=s),
        "members": _l("members.MemberList", slug=s),
        "cohorts": _l("communities.CohortList", slug=s),
        "join": _l("communities.JoinCommunity", method="POST", slug=s),
        "opportunities": _l("opportunities.OpportunityList", slug=s),
        "events": _l("events.EventList", slug=s),
        "mentors": _l("mentorship.MentorList", slug=s),
        "stats": _l("communities.CommunityStats", slug=s),
        "map": _l("communities.CommunityMap", slug=s),
    }


def member_links(m):
    s, uid = m.community.slug, m.user_id
    out = {"self": _l("members.MemberDetail", slug=s, user_id=uid),
           "profile": _l("me.PublicProfile", user_id=uid)}
    if m.status == "pending":
        out["vouch"] = _l("members.Vouching", method="POST", slug=s, user_id=uid)
    return out


def opportunity_links(o):
    return {"self": _l("opportunities.OpportunityDetail", opp_id=o.id),
            "community": _l("communities.CommunityDetail", slug=o.community.slug)}


def event_links(e):
    return {"self": _l("events.EventDetail", event_id=e.id),
            "rsvp": _l("events.EventRsvp", method="PUT", event_id=e.id),
            "calendar": _l("events.EventCalendar", event_id=e.id),
            "community": _l("communities.CommunityDetail", slug=e.community.slug)}


def mentorship_links(m):
    return {"self": _l("mentorship.MentorshipDetail", mentorship_id=m.id),
            "community": _l("communities.CommunityDetail", slug=m.community.slug)}


def page_links(endpoint, page, pages, **kw):
    out = {"self": url_for(endpoint, page=page, **kw)}
    if page > 1:
        out["prev"] = url_for(endpoint, page=page - 1, **kw)
    if page < pages:
        out["next"] = url_for(endpoint, page=page + 1, **kw)
    return out
