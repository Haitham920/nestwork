"""Transparent mentor match score (0-100). Every point can be explained."""
W_SKILL, W_INDUSTRY, W_CITY, W_COHORT = 50, 20, 15, 15


def _norm(s):
    return (s or "").strip().lower()


def score(mentee, mentor, mentee_membership, mentor_membership) -> dict:
    wants = {s.lower() for s in mentee.skills("wants")}
    has = {s.lower() for s in mentor.skills("has")}
    why, breakdown = [], {}

    union = wants | has
    shared = wants & has
    skill_pts = round(W_SKILL * len(shared) / len(union)) if union else 0     # Jaccard similarity
    breakdown["skills"] = skill_pts
    if shared:
        why.append(f"{len(shared)} of {len(wants)} skills you want to learn" if wants else f"{len(shared)} shared skills")

    ind = W_INDUSTRY if _norm(mentee.industry) and _norm(mentee.industry) == _norm(mentor.industry) else 0
    breakdown["industry"] = ind
    if ind:
        why.append("same industry")

    city = W_CITY if _norm(mentee.city) and _norm(mentee.city) == _norm(mentor.city) else 0
    breakdown["city"] = city
    if city:
        why.append("same city")

    coh = 0
    mc, tc = mentee_membership.cohort, mentor_membership.cohort
    if mc and tc:
        if mc.id == tc.id:
            coh = W_COHORT
            why.append("same cohort")
        elif mc.year and tc.year and abs(mc.year - tc.year) <= 2:
            coh = 8
            why.append("close cohort year")
    breakdown["cohort"] = coh

    total = min(100, sum(breakdown.values()))
    return {"score": total, "breakdown": breakdown, "why": why}
