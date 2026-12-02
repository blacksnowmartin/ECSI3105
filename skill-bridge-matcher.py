from collections import defaultdict
from dataclasses import dataclass, field


@dataclass(frozen=True)
class JobSeeker:
    name: str
    county: str
    skills: set[str]
    has_smartphone: bool
    available_hours_per_week: int


@dataclass
class MicroOpportunity:
    title: str
    county: str
    required_skills: set[str]
    weekly_hours: int
    weekly_pay_kes: int
    offers_micro_stipend_training: bool
    requires_smartphone: bool = False  # 1. Activates seeker.has_smartphone
    available_slots: int = 1           # 2. Prevents double-booking finite gigs


@dataclass(frozen=True)
class MatchResult:
    """Structured output instead of raw tuples for cleaner downstream use."""
    opportunity_title: str
    weekly_pay_kes: int
    match_type: str
    missing_skill: str | None = None


def match_opportunities(
    seekers: list[JobSeeker],
    opportunities: list[MicroOpportunity],
    bridge_pay_ratio: float = 0.70,
) -> dict[str, list[MatchResult]]:
    """Matches seekers to local gigs or skill-bridge tracks based on county,
    device eligibility, slot capacity, time capacity, and hourly value.
    """
    assignments: dict[str, list[MatchResult]] = {s.name: [] for s in seekers}
    remaining_hours = {s.name: s.available_hours_per_week for s in seekers}

    # 3. Pre-group opportunities by normalized county -> O(1) lookup instead of scanning all gigs
    opps_by_county: dict[str, list[MicroOpportunity]] = defaultdict(list)
    for opp in opportunities:
        opps_by_county[opp.county.strip().lower()].append(opp)

    # 4. Sort seekers (e.g., those with fewer hours or no smartphone get matched first to scarce non-digital gigs)
    prioritized_seekers = sorted(seekers, key=lambda s: (s.has_smartphone, s.available_hours_per_week))

    for seeker in prioritized_seekers:
        local_opps = opps_by_county.get(seeker.county.strip().lower(), [])
        if not local_opps:
            continue

        # 5. Rank by exact match first, then effective KES per hour (hourly yield), then total pay
        ranked_opps = sorted(
            local_opps,
            key=lambda opp: (
                len(opp.required_skills - seeker.skills) == 0,
                opp.weekly_pay_kes / max(opp.weekly_hours, 1),
                opp.weekly_pay_kes,
            ),
            reverse=True,
        )

        for opp in ranked_opps:
            if opp.available_slots <= 0:
                continue
            if opp.weekly_hours > remaining_hours[seeker.name]:
                continue
            if opp.requires_smartphone and not seeker.has_smartphone:
                continue

            missing_skills = opp.required_skills - seeker.skills

            # Case 1: Direct skill match
            if not missing_skills:
                assignments[seeker.name].append(
                    MatchResult(opp.title, opp.weekly_pay_kes, "Direct Match")
                )
                remaining_hours[seeker.name] -= opp.weekly_hours
                opp.available_slots -= 1

            # Case 2: 1-skill gap covered by micro-stipend training
            elif len(missing_skills) == 1 and opp.offers_micro_stipend_training:
                needed = next(iter(missing_skills))
                stipend_pay = int(opp.weekly_pay_kes * bridge_pay_ratio)
                assignments[seeker.name].append(
                    MatchResult(
                        f"{opp.title} [Bridge: learn '{needed}']",
                        stipend_pay,
                        "Skill-Bridge Track",
                        missing_skill=needed,
                    )
                )
                remaining_hours[seeker.name] -= opp.weekly_hours
                opp.available_slots -= 1

    return assignments


if __name__ == "__main__":
    seekers = [
        JobSeeker("Amina", "Nairobi", {"excel", "customer_service"}, True, 30),
        JobSeeker("Brian", "Kisumu", {"plumbing", "basic_math"}, False, 40),
        JobSeeker("Faith", "Mombasa", {"photography", "social_media"}, True, 25),
    ]

    opportunities = [
        MicroOpportunity(
            "SME Inventory & M-Pesa Ledger Audit",
            "Nairobi",
            {"excel", "bookkeeping"},
            15,
            6500,
            offers_micro_stipend_training=True,
            requires_smartphone=True,
            available_slots=2,
        ),
        MicroOpportunity(
            "Shop Helpdesk & Order Follow-up",
            "Nairobi",
            {"customer_service"},
            15,
            5000,
            offers_micro_stipend_training=False,
            requires_smartphone=False,
            available_slots=1,
        ),
        MicroOpportunity(
            "Water Tank & Pipe Maintenance Sprint",
            "Kisumu",
            {"plumbing"},
            20,
            8000,
            offers_micro_stipend_training=False,
            requires_smartphone=False,
            available_slots=1,
        ),
        MicroOpportunity(
            "Local Brand Reels & Product Shoots",
            "Mombasa",
            {"photography", "social_media"},
            20,
            7500,
            offers_micro_stipend_training=False,
            requires_smartphone=True,
            available_slots=1,
        ),
    ]

    results = match_opportunities(seekers, opportunities)
    for seeker in seekers:
        gigs = results[seeker.name]
        total_kes = sum(g.weekly_pay_kes for g in gigs)
        hours_used = sum(
            opp.weekly_hours
            for opp in opportunities
            for g in gigs
            if g.opportunity_title.startswith(opp.title)
        )
        print(
            f"\n{seeker.name} ({seeker.county} | Est. income: KES {total_kes:,}/wk | "
            f"Hours: {hours_used}/{seeker.available_hours_per_week}h):"
        )
        if not gigs:
            print("  - No immediate local match; queue for county TVET/digital hub.")
        for gig in gigs:
            print(f"  - [{gig.match_type}] {gig.opportunity_title} -> KES {gig.weekly_pay_kes:,}/wk")
