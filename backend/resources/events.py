from flask import Response
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from extensions import db
from models import Event, RSVP
from schemas import EventSchema, EventUpdateSchema, PageArgs, RsvpSchema, page_schema
from services import webhooks
from services.ics import event_to_ics
from utils import apply_updates, auth_required, current_user, get_community, paginate, require_member

blp = Blueprint("events", __name__, url_prefix="/api/v1", description="Community events, RSVPs and calendar export")


@blp.route("/communities/<slug>/events")
class EventList(MethodView):
    @auth_required
    @blp.arguments(PageArgs, location="query")
    @blp.response(200, page_schema(EventSchema, "EventPage"))
    def get(self, args, slug):
        c = get_community(slug)
        require_member(c, current_user())
        return paginate(Event.query.filter_by(community_id=c.id).order_by(Event.starts_at), "events.EventList",
                        args["page"], args["per_page"], slug=slug)

    @auth_required
    @blp.arguments(EventSchema)
    @blp.response(201, EventSchema)
    def post(self, data, slug):
        c = get_community(slug)
        me = require_member(c, current_user(), "admin")
        ev = Event(community_id=c.id, creator_id=me.user_id, **data)
        db.session.add(ev)
        db.session.commit()
        webhooks.dispatch(c.id, "event.created", {"id": ev.id, "title": ev.title, "starts_at": ev.starts_at.isoformat(),
                                                 "community": c.slug})
        return ev


def _get(event_id):
    ev = db.session.get(Event, event_id)
    if not ev:
        abort(404, message="Event not found.")
    return ev


@blp.route("/events/<int:event_id>")
class EventDetail(MethodView):
    @auth_required
    @blp.response(200, EventSchema)
    def get(self, event_id):
        ev = _get(event_id)
        require_member(ev.community, current_user())
        return ev

    @auth_required
    @blp.arguments(EventUpdateSchema)
    @blp.response(200, EventSchema)
    def patch(self, data, event_id):
        ev = _get(event_id)
        require_member(ev.community, current_user(), "admin")
        apply_updates(ev, data)
        db.session.commit()
        return ev

    @auth_required
    @blp.response(204)
    def delete(self, event_id):
        ev = _get(event_id)
        require_member(ev.community, current_user(), "admin")
        db.session.delete(ev)
        db.session.commit()


@blp.route("/events/<int:event_id>/rsvp")
class EventRsvp(MethodView):
    @auth_required
    @blp.arguments(RsvpSchema)
    @blp.response(200, EventSchema)
    @blp.doc(description="PUT is idempotent: sending the same RSVP twice leaves exactly one RSVP, in the same state.")
    def put(self, data, event_id):
        ev = _get(event_id)
        me = require_member(ev.community, current_user())
        rsvp = RSVP.query.filter_by(event_id=ev.id, user_id=me.user_id).first()
        if rsvp:
            rsvp.status = data["status"]
        else:
            db.session.add(RSVP(event_id=ev.id, user_id=me.user_id, status=data["status"]))
        db.session.commit()
        db.session.refresh(ev)
        return ev

    @auth_required
    @blp.response(204)
    def delete(self, event_id):
        ev = _get(event_id)
        me = require_member(ev.community, current_user())
        RSVP.query.filter_by(event_id=ev.id, user_id=me.user_id).delete()
        db.session.commit()


@blp.route("/events/<int:event_id>/calendar.ics")
class EventCalendar(MethodView):
    @auth_required
    @blp.response(200)
    @blp.doc(description="iCalendar file: opens in Google Calendar, Outlook and Apple Calendar.")
    def get(self, event_id):
        ev = _get(event_id)
        require_member(ev.community, current_user())
        return Response(event_to_ics(ev), mimetype="text/calendar",
                        headers={"Content-Disposition": f'attachment; filename="event-{ev.id}.ics"'})
