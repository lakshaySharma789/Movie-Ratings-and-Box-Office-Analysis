"""Generate a clearly-labelled SYNTHETIC movie dataset.

Modelled on TMDB/IMDb-style fields with invented titles/directors.
This is NOT real IMDb/TMDB data. Fixed seed => deterministic output.
Writes data/raw/movies_raw.csv (about 600 movies + injected duplicates).

Injected data-quality problems (documented, for the cleaning step to fix):
  - exact duplicate rows
  - missing budget (blank) and zero budget
  - zero revenue and missing revenue (blank)
  - inconsistent genre casing / whitespace (e.g. " action |DRAMA ")
  - invalid ratings > 10
  - missing director
  - zero / negative runtime
"""
import csv
import random
from pathlib import Path

SEED = 42
N_MOVIES = 600
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "movies_raw.csv"

# genre -> (typical budget USD, revenue multiplier, mean rating)
GENRES = {
    "Action": (65_000_000, 2.6, 6.6),
    "Adventure": (80_000_000, 2.9, 6.9),
    "Animation": (70_000_000, 3.1, 7.4),
    "Comedy": (28_000_000, 2.7, 6.5),
    "Crime": (30_000_000, 2.2, 7.1),
    "Drama": (18_000_000, 2.0, 7.3),
    "Horror": (9_000_000, 3.4, 6.0),
    "Romance": (16_000_000, 2.1, 6.7),
    "Sci-Fi": (85_000_000, 2.7, 7.0),
    "Thriller": (32_000_000, 2.4, 6.8),
}
COUNTRIES = [("USA", "English"), ("UK", "English"), ("India", "Hindi"),
             ("France", "French"), ("Japan", "Japanese"), ("South Korea", "Korean"),
             ("Germany", "German"), ("Australia", "English")]
FIRST = ["Aarav", "Maya", "Liam", "Sofia", "Kenji", "Priya", "Noah", "Ines",
         "Mateo", "Zara", "Felix", "Ananya", "Omar", "Lena", "Ravi", "Clara"]
LAST = ["Sharma", "Novak", "Garcia", "Kim", "Patel", "Brown", "Tanaka", "Ali",
        "Muller", "Rossi", "Singh", "Dubois", "Park", "Costa", "Weber", "Nair"]
TITLE_A = ["Silent", "Crimson", "Golden", "Midnight", "Hidden", "Broken", "Electric",
           "Paper", "Iron", "Velvet", "Distant", "Burning", "Frozen", "Scarlet",
           "Lonely", "Radiant", "Shadow", "Crystal", "Wild", "Gentle"]
TITLE_B = ["Harbour", "Empire", "Garden", "Signal", "Voyage", "Mirror", "Kingdom",
           "River", "Circuit", "Lantern", "Monsoon", "Archive", "Frontier",
           "Melody", "Fortress", "Compass", "Horizon", "Labyrinth", "Orchard", "Summit"]


def make_movies(rng):
    titles, rows = set(), []
    genre_names = list(GENRES)
    for i in range(1, N_MOVIES + 1):
        while True:
            title = f"The {rng.choice(TITLE_A)} {rng.choice(TITLE_B)}"
            if rng.random() < 0.35:
                title += f" {rng.randint(2, 9)}"
            if title not in titles:
                titles.add(title)
                break
        year = rng.randint(2000, 2024)
        primary = rng.choice(genre_names)
        genres = [primary]
        if rng.random() < 0.45: # multi-genre movie
            second = rng.choice([g for g in genre_names if g != primary])
            genres.append(second)
        if rng.random() < 0.10:
            third = rng.choice([g for g in genre_names if g not in genres])
            genres.append(third)
        base_budget, multiplier, mean_rating = GENRES[primary]
        inflation = 1 + (year - 2000) * 0.015
        budget = max(500_000, rng.lognormvariate(0, 0.65) * base_budget * inflation)
        rating = min(9.4, max(3.5, rng.gauss(mean_rating, 0.85)))
        # Higher rating and bigger budget both help revenue, with noise/flops.
        rating_factor = 0.45 + (rating - 3.5) / 6 * 1.5
        revenue = budget * multiplier * rating_factor * rng.lognormvariate(0, 0.75)
        if rng.random() < 0.16: # flop
            revenue *= rng.uniform(0.08, 0.55)
        country, language = rng.choices(COUNTRIES, weights=[42, 10, 12, 7, 8, 7, 6, 8])[0]
        rows.append({
            "movie_id": i,
            "title": title,
            "release_date": f"{year}-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}",
            "release_year": year,
            "genres": "|".join(genres),
            "director": f"{rng.choice(FIRST)} {rng.choice(LAST)}",
            "country": country,
            "language": language,
            "runtime_min": int(min(190, max(72, rng.gauss(112, 22)))),
            "budget_usd": int(budget),
            "revenue_usd": int(revenue),
            "rating": round(rating, 1),
            "votes": int(max(120, (rating - 3) ** 2 * rng.uniform(900, 9000) * (1 + (year - 2000) / 30))),
        })
    return rows


def inject_problems(rows, rng):
    """Inject documented quality problems into copies of rows (by index)."""
    idx = rng.sample(range(len(rows)), 220)
    def take(n):
        nonlocal idx
        chosen, idx = idx[:n], idx[n:]
        return chosen
    for i in take(40):
        rows[i]["budget_usd"] = "" # missing budget
    for i in take(15):
        rows[i]["budget_usd"] = 0 # zero budget (unknown)
    for i in take(35):
        rows[i]["revenue_usd"] = 0 # zero revenue (unknown)
    for i in take(10):
        rows[i]["revenue_usd"] = "" # missing revenue
    for i in take(60): # inconsistent genre casing/space
        parts = rows[i]["genres"].split("|")
        rows[i]["genres"] = " | ".join(
            p.upper() if j % 2 == 0 else " " + p.lower() + " "
            for j, p in enumerate(parts))
    for i in take(6):
        rows[i]["rating"] = round(rng.uniform(10.5, 14.0), 1) # invalid rating
    for i in take(20):
        rows[i]["director"] = "" # missing director
    for i in take(5):
        rows[i]["runtime_min"] = rng.choice([0, -15, -90]) # invalid runtime
    duplicates = [dict(rows[i]) for i in rng.sample(range(len(rows)), 8)]
    return rows + duplicates # exact duplicate rows appended


def main():
    rng = random.Random(SEED)
    rows = inject_problems(make_movies(rng), rng)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} raw rows ({N_MOVIES} movies + 8 duplicates) to {OUT}")


if __name__ == "__main__":
    main()
