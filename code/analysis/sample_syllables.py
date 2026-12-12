import argparse
import csv
import random
from collections import defaultdict
from itertools import combinations
from math import sqrt
from pathlib import Path
from statistics import mean, stdev


RESULTS_DIR = Path(__file__).resolve().parent / "res"
CODA_GROUPS = ("t", "p or ʔ", "0")
SAMPLE_SIZE = 5
FIELDS = ("syllable-id", "character", "coda", "n_tokens", "mean_duration")


def calculate_means(input_path):
    durations = defaultdict(list)
    metadata = {}
    with input_path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            syllable_id = row["syllable-id"]
            labels = (row["character"], row["coda"])
            if metadata.setdefault(syllable_id, labels) != labels:
                raise ValueError(f"Inconsistent character or coda for {syllable_id}")
            durations[syllable_id].append(float(row["duration"]))

    results = []
    for syllable_id, values in sorted(durations.items()):
        character, coda = metadata[syllable_id]
        results.append({
            "syllable-id": syllable_id,
            "character": character,
            "coda": coda,
            "n_tokens": len(values),
            "mean_duration": mean(values),
        })
    return results


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Average durations and sample syllables by coda.")
    parser.add_argument("--seed", type=int, help="Set the random seed for a repeatable sample.")
    args = parser.parse_args()
    rng = random.Random(1)
    means = calculate_means(RESULTS_DIR / "rhyme_durations.csv")

    pools = defaultdict(list)
    for row in means:
        coda = row["coda"]
        group = "p or ʔ" if coda in {"p", "ʔ"} else coda
        pools[group].append(row)

    sample = []
    group_stats = []
    for group in CODA_GROUPS:
        pool = pools[group]
        if len(pool) < SAMPLE_SIZE:
            parser.error(f"Coda group {group!r} has {len(pool)} syllables; {SAMPLE_SIZE} required.")
        selected = rng.sample(pool, SAMPLE_SIZE)
        sample.extend(dict(row, coda_group=group) for row in selected)
        group_stats.append({
            "coda_group": group,
            "n_syllables": len(selected),
            "group_mean_duration": mean(row["mean_duration"] for row in selected),
            "sd_mean_duration": stdev(row["mean_duration"] for row in selected),
        })

    pairwise = []
    for first, second in combinations(group_stats, 2):
        df_first = first["n_syllables"] - 1
        df_second = second["n_syllables"] - 1
        pooled_sd = sqrt(
            (df_first * first["sd_mean_duration"] ** 2
             + df_second * second["sd_mean_duration"] ** 2)
            / (df_first + df_second)
        )
        difference = first["group_mean_duration"] - second["group_mean_duration"]
        pairwise.append({
            "first_group": first["coda_group"],
            "second_group": second["coda_group"],
            "cohens_d": difference / pooled_sd if pooled_sd else "",
        })

    write_csv(RESULTS_DIR / "syllable_mean_durations.csv", FIELDS, means)
    write_csv(RESULTS_DIR / "sampled_syllables.csv", ("coda_group", *FIELDS), sample)
    write_csv(
        RESULTS_DIR / "sampled_group_sd.csv",
        ("coda_group", "n_syllables", "group_mean_duration", "sd_mean_duration"),
        group_stats,
    )
    write_csv(
        RESULTS_DIR / "sampled_pairwise_cohens_d.csv",
        ("first_group", "second_group", "cohens_d"),
        pairwise,
    )


if __name__ == "__main__":
    main()
