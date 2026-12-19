
from pathlib import Path
import random
import shutil
import csv

# Source folder containing your 10 movies
SOURCE = Path(
    r"C:\Users\bhamr\Violence_Project\reviewed_moviewise"
)

# Your Git repository
REPO = Path(
    r"C:\Users\bhamr\Violence_Project\WeaponDetection"
)

OUTPUT = REPO / "Selected_Images"
REPORTS = REPO / "Dataset_Reports"

NEGATIVE_RATIO = 0.15
RANDOM_SEED = 42

EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# Find movie folders
movies = sorted(p for p in SOURCE.iterdir() if p.is_dir())

positive = []
negative = []
summary = []

for movie_folder in movies:
    movie = movie_folder.name

    pos_folder = movie_folder / "weapon_present"
    neg_folder = movie_folder / "weapon_absent"

    pos_images = [
        p for p in pos_folder.rglob("*")
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    ] if pos_folder.exists() else []

    neg_images = [
        p for p in neg_folder.rglob("*")
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    ] if neg_folder.exists() else []

    positive.extend((movie, p) for p in pos_images)
    negative.extend((movie, p) for p in neg_images)

    summary.append([movie, len(pos_images), len(neg_images)])

    print(f"{movie}: Positive={len(pos_images)}, Negative={len(neg_images)}")

# Randomly select 15% of the total positive count
negative_count = round(len(positive) * NEGATIVE_RATIO)

if negative_count > len(negative):
    raise ValueError("Not enough negative images!")

rng = random.Random(RANDOM_SEED)
selected_negative = rng.sample(negative, negative_count)

# Prevent accidental overwriting
if OUTPUT.exists() and any(OUTPUT.iterdir()):
    raise FileExistsError(
        "Selected_Images is not empty. Back it up or rename it first."
    )

# Create output directories
for category in ["weapon_present", "weapon_absent"]:
    (OUTPUT / category).mkdir(parents=True, exist_ok=True)

REPORTS.mkdir(parents=True, exist_ok=True)

manifest = []

def copy_image(movie, source, category):
    destination_folder = OUTPUT / category / movie
    destination_folder.mkdir(parents=True, exist_ok=True)

    destination = destination_folder / source.name

    if destination.exists():
        raise FileExistsError(f"Duplicate filename: {destination}")

    shutil.copy2(source, destination)

    manifest.append([
        movie, category, str(source), str(destination)
    ])

# Copy every positive image
for movie, path in positive:
    copy_image(movie, path, "weapon_present")

# Copy selected negative images
for movie, path in selected_negative:
    copy_image(movie, path, "weapon_absent")

# Save image manifest
with open(REPORTS / "selected_images_manifest.csv",
          "w", newline="", encoding="utf-8") as f:

    writer = csv.writer(f)
    writer.writerow(["Movie", "Category", "Source", "Destination"])
    writer.writerows(manifest)

# Save movie-wise summary
with open(REPORTS / "selection_summary.csv",
          "w", newline="", encoding="utf-8") as f:

    writer = csv.writer(f)
    writer.writerow(["Movie", "Positive_Available", "Negative_Available"])
    writer.writerows(summary)

print("\n========== COMPLETED ==========")
print("Movies processed:", len(movies))
print("Positive images:", len(positive))
print("Negative images available:", len(negative))
print("Negative images selected:", negative_count)
print("Total selected images:", len(manifest))
print("Output folder:", OUTPUT)
