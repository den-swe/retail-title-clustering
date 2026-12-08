"""Group listing titles using character TF-IDF and K-means."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score


def read_titles(path):
    titles = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    titles = list(dict.fromkeys(titles))
    if len(titles) < 3:
        raise ValueError("At least three distinct titles are required.")
    return titles


def run(source, output, seed=42):
    titles = read_titles(source)
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    vectors = vectorizer.fit_transform(titles)
    trials = []
    for k in range(2, min(len(titles), 7)):
        model = KMeans(n_clusters=k, n_init=10, random_state=seed)
        labels = model.fit_predict(vectors)
        if 2 <= len(set(labels)) < len(titles):
            trials.append((float(silhouette_score(vectors, labels, metric="cosine")), k, labels))
    if not trials:
        raise ValueError("The input did not produce enough distinct clusters.")

    _, chosen_k, labels = max(trials, key=lambda trial: trial[0])
    groups = {cluster: [] for cluster in sorted(set(map(int, labels)))}
    for title, label in zip(titles, labels):
        groups[int(label)].append(title)

    output.mkdir(parents=True, exist_ok=True)
    with (output / "clusters.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["cluster", "title"])
        for cluster, members in groups.items():
            writer.writerows((cluster, title) for title in members)

    report = {
        "titles": len(titles),
        "input_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "seed": seed,
        "chosen_k": chosen_k,
        "trials": [{"k": k, "silhouette": round(score, 4)} for score, k, _ in trials],
        "groups": groups,
    }
    (output / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    ax.plot([k for _, k, _ in trials], [score for score, _, _ in trials], marker="o")
    ax.axvline(chosen_k, linestyle="--", color="gray", label=f"Selected k = {chosen_k}")
    ax.set(xlabel="Number of clusters", ylabel="Cosine silhouette", title="Listing title clustering")
    ax.legend()
    fig.savefig(output / "silhouette.png", dpi=150)
    plt.close(fig)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/titles.txt"))
    parser.add_argument("--output", type=Path, default=Path("reports"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(run(args.input, args.output, args.seed), ensure_ascii=False, indent=2))
