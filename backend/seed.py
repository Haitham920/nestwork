"""Demo data: fictional communities and ~40 fictional members. Run: flask --app app seed"""
import random
from datetime import date, datetime, timedelta

from extensions import db
from models import (Cohort, Community, Event, Experience, Invitation, Membership, Mentorship, Opportunity, RSVP, Skill,
                    User, UserSkill, Vouch)
from services.geocoding import geocode

random.seed(7)
CITIES = ["Tunis", "Paris", "Montreal", "Berlin", "Dubai", "Lyon", "Toronto", "London", "Casablanca", "Munich", "Sfax", "Ariana"]
INDUSTRIES = ["Software", "Data & AI", "Finance", "Consulting", "Education", "Non-profit", "Engineering", "Marketing"]
FIRST = ["Amine", "Sarra", "Yassine", "Ines", "Mehdi", "Nour", "Khalil", "Rim", "Omar", "Salma", "Hatem", "Lina", "Aymen",
         "Mariem", "Skander", "Emna", "Wassim", "Yasmine", "Firas", "Ghofrane", "Bilel", "Cyrine", "Anis", "Dorra", "Fedi",
         "Hajer", "Iheb", "Jihen", "Karim", "Lotfi", "Maha", "Nizar", "Olfa", "Rami", "Sana", "Tarek", "Wafa", "Zied", "Asma", "Ghassen"]
LAST = ["Ben Salah", "Trabelsi", "Jebali", "Mansouri", "Gharbi", "Bouazizi", "Hammami", "Chaabane", "Dridi", "Sassi"]
SKILLS = {
    "tech": ["Python", "Docker", "SQL", "React", "Machine Learning", "ROS", "Embedded C", "Git", "Cloud"],
    "biz": ["Excel", "Power BI", "SQL", "Python", "Statistics", "Marketing", "Finance", "Storytelling"],
    "ngo": ["Project Management", "Fundraising", "Public Speaking", "Photography", "Event Planning"],
}
COMMUNITIES = [
    ("insat-robotics", "INSAT Robotics Club Alumni (demo)", "club", "public", "tech",
     "Fictional alumni network of a university robotics club.", "Software"),
    ("tbs-analytics", "TBS Business Analytics Club Alumni (demo)", "club", "public", "biz",
     "Fictional alumni network of a business-school analytics club.", "Data & AI"),
    ("tunis-code-bootcamp", "Tunis Code Bootcamp - all cohorts (demo)", "bootcamp", "public", "tech",
     "Fictional bootcamp with several cohorts.", "Software"),
    ("green-volunteers", "Green Volunteers Tunisia (demo)", "ngo", "public", "ngo",
     "Fictional NGO of environmental volunteers.", "Non-profit"),
    ("lycee-ariana-2021", "Lycee Pilote Ariana - Class of 2021 (demo)", "school", "private", "biz",
     "Fictional private class network.", "Education"),
]


def get_skill(name):
    s = Skill.query.filter_by(name=name).first()
    if not s:
        s = Skill(name=name)
        db.session.add(s)
        db.session.flush()
    return s


def make_user(email, name, city, industry, skills, wants, mentor):
    u = User.query.filter_by(email=email).first()
    if u:
        return u
    geo = geocode(city)
    u = User(email=email, full_name=name, city=city, industry=industry, open_to_mentor=mentor,
             headline=f"{industry} - {city}", latitude=geo[0] if geo else None, longitude=geo[1] if geo else None,
             country=geo[2] if geo else None)
    db.session.add(u)
    db.session.flush()
    for kind, names in (("has", skills), ("wants", wants)):
        for n in names:
            db.session.add(UserSkill(user_id=u.id, skill_id=get_skill(n).id, kind=kind))
    for i in range(random.randint(1, 3)):
        start = date(2016 + i * 2, random.randint(1, 12), 1)
        db.session.add(Experience(user_id=u.id, title=random.choice(["Junior Engineer", "Analyst", "Project Lead", "Consultant", "Volunteer Coordinator", "Data Scientist"]),
                                  organization=random.choice(["Orange", "Vermeg", "BIAT", "Talan", "Capgemini", "UNDP", "Sofrecom", "Ubisoft"]),
                                  city=city, start_date=start, end_date=start + timedelta(days=700) if i < 2 else None))
    return u


def run():
    db.create_all()
    if Community.query.filter_by(slug="insat-robotics").first():
        print("Demo data already present - nothing to do.")
        return
    demo = make_user("demo@nestwork.test", "Demo Alumni", "Tunis", "Software", ["Python", "Docker", "SQL"], ["Public Speaking"], True)
    demo2 = make_user("demo2@nestwork.test", "Demo Admin", "Paris", "Data & AI", ["Machine Learning", "Python"], ["Cloud"], True)
    idx = 0
    for slug, name, ctype, vis, pool, desc, industry in COMMUNITIES:
        c = Community(slug=slug, name=name, type=ctype, visibility=vis, description=desc + " All people and data are fictional.")
        db.session.add(c)
        db.session.flush()
        years = [2020, 2022, 2024] if ctype != "school" else [2021]
        cohorts = [Cohort(community_id=c.id, label=(f"Class of {y}" if ctype != "bootcamp" else f"Spring {y}"), year=y) for y in years]
        db.session.add_all(cohorts)
        db.session.flush()
        owner = demo2 if slug in ("tbs-analytics", "green-volunteers") else demo
        other = demo if owner is demo2 else demo2
        db.session.add(Membership(user_id=owner.id, community_id=c.id, role="owner", status="verified", cohort_id=cohorts[0].id))
        if slug in ("insat-robotics", "tunis-code-bootcamp", "lycee-ariana-2021", "tbs-analytics"):
            db.session.add(Membership(user_id=other.id, community_id=c.id, role="admin" if slug == "tbs-analytics" else "member",
                                      status="verified", cohort_id=cohorts[-1].id))
        db.session.add(Invitation(community_id=c.id, code=f"DEMO-{slug[:6].upper()}", max_uses=1000))
        members = []
        for _ in range(8 if vis == "public" else 5):
            fn, ln = FIRST[idx % len(FIRST)], LAST[idx % len(LAST)]
            idx += 1
            sk = random.sample(SKILLS[pool], 3)
            want = random.sample([s for s in SKILLS[pool] if s not in sk], 2)
            u = make_user(f"{fn.lower()}.{ln.lower().replace(' ', '')}{idx}@demo.nestwork.test", f"{fn} {ln}",
                          random.choice(CITIES), random.choice([industry, random.choice(INDUSTRIES)]), sk, want, random.random() < .45)
            m = Membership(user_id=u.id, community_id=c.id, role="member", status="verified", cohort_id=random.choice(cohorts).id)
            db.session.add(m)
            members.append((u, m))
        db.session.flush()
        if slug == "insat-robotics":      # two pending members waiting for vouches, to show the trust flow
            for n in range(2):
                u = make_user(f"pending{n}@demo.nestwork.test", f"Pending Candidate {n + 1}", "Tunis", "Software", ["Python"], ["Docker"], False)
                pm = Membership(user_id=u.id, community_id=c.id, status="pending")
                db.session.add(pm)
                db.session.flush()
                if n == 1:
                    db.session.add(Vouch(voucher_id=members[0][1].id, candidate_id=pm.id))
        for t, comp, typ in random.sample([("Junior Backend Developer", "Vermeg", "job"), ("Data Analyst Intern", "BIAT", "internship"),
                                           ("Freelance Web Designer", "Studio Nour", "freelance"), ("Embedded Engineer", "Valeo", "job")], 3):
            db.session.add(Opportunity(community_id=c.id, poster_id=random.choice(members)[0].id, type=typ, title=t, company=comp,
                                       city=random.choice(CITIES), remote=random.random() < .4, referral_available=random.random() < .5,
                                       description="Fictional demo opportunity.", apply_url="https://example.com/apply",
                                       deadline=date.today() + timedelta(days=random.randint(20, 90))))
        for k, (title, loc) in enumerate([("Annual alumni reunion", "Tunis, Lac 2"), ("Career talk: breaking into tech", None)]):
            ev = Event(community_id=c.id, creator_id=owner.id, title=title, location=loc, online_url=None if loc else "https://meet.example.com/nestwork",
                       description="Fictional demo event.", starts_at=datetime.now().replace(hour=18, minute=0, second=0, microsecond=0) + timedelta(days=14 * (k + 1)))
            db.session.add(ev)
            db.session.flush()
            for u, _ in random.sample(members, 3):
                db.session.add(RSVP(event_id=ev.id, user_id=u.id, status="going"))
        mentor = next((u for u, _ in members if u.open_to_mentor), None)
        if mentor:
            db.session.add(Mentorship(community_id=c.id, mentor_id=mentor.id, mentee_id=owner.id, topic="Career path advice", status="accepted", match_score=40))
    db.session.commit()
    print("Seeded 5 demo communities. Sign in with demo@nestwork.test or demo2@nestwork.test (needs ENABLE_DEV_LOGIN=1).")


if __name__ == "__main__":
    from app import app as _app
    with _app.app_context():
        run()
