# Retail Title Clustering

An unsupervised learning project that groups 800 real product names from a UK online retailer. It uses character-level TF-IDF and K-means without predefined categories.

![Cluster sizes and example product names](reports/overview.png)

Among the five cluster counts tested, six gave the highest cosine silhouette score (**0.0318**). The low score suggests weak separation in this feature space. The [full cluster assignments](reports/clusters.csv) let you inspect the grouping directly.

## Dataset

[Daqing Chen, Online Retail, UCI Machine Learning Repository, 2015](https://doi.org/10.24432/C5BW33) · [Dataset page](https://archive.ics.uci.edu/dataset/352/online-retail) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The source field is `Description`. The loader keeps transaction lines with positive quantity and price, normalizes whitespace and case, removes duplicate names, and samples 800 titles with a fixed seed. The export contains product names only. [Data provenance](data/source.json) records the transformations, seed, and SHA-256 checksums. The prepared titles and cluster CSV are shared under CC BY 4.0 with attribution to the source dataset.

## Run locally

Use Python 3.12. Run the following from the repository root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cluster.py
python plot_report.py
```

The archive includes the title sample. Run `python download_data.py` to reconstruct it from the UCI CSV.

## Method and outputs

1. Character-level TF-IDF represents titles by short sequences of characters.
2. K-means builds candidate groupings with two to six clusters.
3. Cosine silhouette is used to select among these candidates. The [JSON report](reports/report.json) records every score and the resulting groups.

## Limitations

The titles come from one retailer. Similar wording can put different products in the same group. Silhouette measures how well groups separate in the feature space. Use the actual product titles to judge whether a group makes sense. Exact cluster assignments can vary across platforms.
