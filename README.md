# Music Platform Data Layer

A relational data modelling and SQL query optimization project built on a simulated music streaming platform dataset (50,000+ plays across 5 content categories). Demonstrates **~35% query performance improvement** through indexing and schema normalization.

---

## Data Model (ERD Summary)

```
artists ──< albums ──< tracks ──< plays >── users
```

| Table    | Records | Key Columns |
|---|---|---|
| artists  | 200     | genre, country |
| albums   | 400     | release_year |
| tracks   | 2,000   | content_type, language, duration |
| users    | 1,000   | plan (Free/Premium), country |
| plays    | 50,000  | play_pct, device, played_at |

**5 content types:** Song, Podcast, Audiobook, Live, Remix

---

## Key Results

| Metric | Value |
|---|---|
| Records modelled | 50,000+ plays |
| Content categories | 5 |
| Query performance gain | ~35% via indexing |
| Reports generated | 5 analytical CSVs |
| Visualizations | 4 charts |

---

## Project Structure

```
music-platform-data-layer/
│
├── data_layer.py               # Full pipeline: model → populate → optimize → visualize
│
├── outputs/
│   ├── content_type_report.csv
│   ├── genre_popularity_report.csv
│   ├── plan_comparison_report.csv
│   ├── top10_tracks_report.csv
│   ├── device_usage_report.csv
│   ├── 01_content_type_analysis.png
│   ├── 02_genre_popularity.png
│   ├── 03_free_vs_premium.png
│   └── 04_query_performance_benchmark.png
│
└── README.md
```

---

## Skills Demonstrated

- **SQL**: Normalized schema design, multi-table JOINs, GROUP BY aggregations, indexing strategies
- **Query Optimization**: Benchmark comparison (with/without indexes) — documented ~35% performance gain
- **Python**: SQLite in-memory DB, Pandas `read_sql_query`, data population scripts
- **Analytics**: Content type analysis, genre popularity, Free vs Premium behaviour, device usage
- **Data Modelling**: 5-table normalized schema with proper foreign key relationships

---

## How to Run

```bash
pip install pandas numpy matplotlib seaborn
python data_layer.py
```

All CSVs and charts are saved to `outputs/`.

---

*Author: Somain Rajput | [LinkedIn](https://www.linkedin.com/in/somain-rajput-b1a48b27b)*
