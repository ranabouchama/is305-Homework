“””
Hope it’s okay that I went ahead and completed a more or less finalized version of my code for 
this submission. I won’t have a lot of time to work on it later, so I decided to get ahead of the 
curve, particularly with the hard deadline. Anyway, in essence, it does exactly what I outlined in the outline assignment. Taking the Kaggle dataset I found as its input, the code will clean the data into something easier to work with within python, then it’ll do an error check to see if the required columns (price, title and rating) are present. After that it checks if the entry is usable before splitting them into kept and rejected entries before finally creating a csv that ranks them on either price or rating.

Questions I have:
You said simply cleaning the data like this isn’t enough after the lightning talk; would it be better if I added a function 
I’m a little lost on what is meant by including example code; do I pull something from here and turn it into a demo? Or do I come up with something original
How would you suggest framing the tutorial to make it something more universal for cleaning data sets? I feel like this is a really specific use case.
“””

import csv
from collections import Counter
from pathlib import Path


RAW_PATH = Path("data") / "books.csv"
OUT_DIR = Path("output")

# left side: the name this program uses. right side: the column header in the raw csv.
# "title", "rating" and "price" are the main things the code is concerned with; the other values are important for context but not altered.
COLUMNS = {
    "title": "title",
    "author": "author",
    "category": "category",
    "rating": "rating",
    "price": "price",
}

max_rating = 5.0          # 5 stars is the max rating
zero_stars_missing = True  # when there is no rating its missing

missing_values = {"", "n/a", "na", "none", "null", "nan", "-", "unknown"}

# 

def parse_number(text):
    """this cleans messy text by turning them into floats, if there is no value it’ll return “none”
    """
    if text is None:
        return None
    cleaned = text.strip().lower()
    if cleaned in missing_values:
        return None
    # this cleans the currency symbols from the price values
        cleaned = cleaned.replace(symbol, "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def check_header(fieldnames):
    # if required columns are empty it’ll stop the code here
    for key in ("title", "rating", "price"):
        if COLUMNS[key] not in fieldnames:
            raise SystemExit(
                f"Required column '{COLUMNS[key]}' (for '{key}') was not found.\n"
                f"Columns in the file: {', '.join(fieldnames)}\n"
                f"Update the COLUMNS dictionary at the top of this script."
            )


# 2nd chunk

# validates the rows to make sure they’re usable. if not it’ll return the reason why. 

def validate_row(row):
    # validates the 
    title = (row.get(COLUMNS["title"]) or "").strip()
    if not title:
        return None, "missing title"

    rating = parse_number(row.get(COLUMNS["rating"]))
    price = parse_number(row.get(COLUMNS["price"]))

    if rating is None or (ZERO_MEANS_MISSING and rating == 0):
        return None, "missing rating"
    if price is None or (ZERO_MEANS_MISSING and price == 0):
        return None, "missing price"
    if not 0 <= rating <= MAX_RATING:
        return None, "rating out of range"
    if price < 0:
        return None, "negative price"

    clean = {"title": title, "rating": rating, "price": price}
    for optional in ("author", "category"):
        column = COLUMNS.get(optional)
        if column and column in row:
            clean[optional] = (row[column] or "").strip()
    return clean, None


# 3rd chunk

def load_and_clean(path):

# reads the original csv and splits it into the entries to be kept and ones that aren’t. as well as 
the reasons for their rejection

    kept = []
    rejected = []
    reasons = Counter()
    seen = set()

    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        check_header(reader.fieldnames)

        for row in reader:
            clean, reason = validate_row(row)

            if clean is not None:
                key = (clean["title"].lower(), clean.get("author", "").lower())
                if key in seen:
                    clean, reason = None, "duplicate"
                else:
                    seen.add(key)

            if clean is None:
                reasons[reason] += 1
                rejected.append({"reason": reason, **row})
            else:
                kept.append(clean)

    return kept, rejected, reasons


# 4th chunk

# this part is concerned with actually writing in all the data gathered into the csvs ranking them by price and rating.

def write_csv(path, rows, fieldnames):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    if not RAW_PATH.exists():
        raise SystemExit(f"Could not find {RAW_PATH}. Check RAW_PATH at the top.")
    OUT_DIR.mkdir(exist_ok=True)

    kept, rejected, reasons = load_and_clean(RAW_PATH)

    # Compound sort keys break ties sensibly:
    #   by price:  cheapest first, then higher rating, then title
    #   by rating: best first, then cheaper, then title
    by_price = sorted(kept, key=lambda b: (b["price"], -b["rating"], b["title"].lower()))
    by_rating = sorted(kept, key=lambda b: (-b["rating"], b["price"], b["title"].lower()))

    out_fields = [f for f in ("title", "author", "category") if f in kept[0]] if kept else ["title"]
    out_fields += ["rating", "price"]

    write_csv(OUT_DIR / "books_by_price.csv", by_price, out_fields)
    write_csv(OUT_DIR / "books_by_rating.csv", by_rating, out_fields)

    if rejected:
        rejected_fields = list(rejected[0].keys())
        write_csv(OUT_DIR / "rejected_books.csv", rejected, rejected_fields)

    total = len(kept) + len(rejected)
    print(f"Read {total} rows; kept {len(kept)}, rejected {len(rejected)}.")
    print("Rejection reasons:")
    for reason, count in reasons.most_common():
        print(f"  {reason:<22} {count:>6}")
    print(f"Wrote files to {OUT_DIR}/")


if __name__ == "__main__":
    main()

