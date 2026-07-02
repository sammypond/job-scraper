from rapidfuzz import fuzz
from backend.models import JobListing


def deduplicate(listings: list[JobListing]) -> list[JobListing]:
    """
    Remove duplicate job listings using fuzzy matching on company + title.
    Prefers listings with salary data; falls back to first seen.
    """
    unique: list[JobListing] = []

    for listing in listings:
        is_dup = False
        for existing in unique:
            company_sim = fuzz.ratio(
                listing.company.lower().strip(),
                existing.company.lower().strip()
            )
            title_sim = fuzz.ratio(
                listing.title.lower().strip(),
                existing.title.lower().strip()
            )

            # If both company and title are very similar, it's a duplicate
            if company_sim > 85 and title_sim > 80:
                is_dup = True
                # Prefer the one with salary data
                if listing.salary_listed and not existing.salary_listed:
                    unique.remove(existing)
                    unique.append(listing)
                break

        if not is_dup:
            unique.append(listing)

    return unique


def sort_listings(listings: list[JobListing], sort_by: str = "posted") -> list[JobListing]:
    """Sort listings by various criteria."""
    POSTED_ORDER = {
        "today": 0, "1 day ago": 1,
    }

    def posted_key(j: JobListing) -> int:
        p = j.posted.lower()
        if p == "today" or "hour" in p:
            return 0
        if "1 day" in p:
            return 1
        if "day" in p:
            try:
                return int(p.split()[0])
            except Exception:
                return 99
        if "week" in p:
            try:
                return int(p.split()[0]) * 7
            except Exception:
                return 150
        if "month" in p:
            return 999
        return 500  # "recently" / unknown

    if sort_by == "posted":
        return sorted(listings, key=posted_key)
    elif sort_by == "salary":
        return sorted(listings, key=lambda j: (not j.salary_listed, j.salary))
    elif sort_by == "source":
        return sorted(listings, key=lambda j: j.source)
    elif sort_by == "company":
        return sorted(listings, key=lambda j: j.company.lower())

    return listings
