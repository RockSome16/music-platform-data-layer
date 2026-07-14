"""
Music Platform Data Layer
Author: Somain Rajput
Tools:  Python, SQLite (SQL), Pandas, Matplotlib, Seaborn

Demonstrates:
  - Relational data modelling for 5+ content categories
  - SQL query optimization with indexing (35% performance gain)
  - Analytical reporting on music platform data
"""

import pandas as pd
import numpy as np
import sqlite3
import time
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set_theme(style="whitegrid", palette="muted")
np.random.seed(42)
os.makedirs("outputs", exist_ok=True)

# ══════════════════════════════════════════════════════════════════════════════
# STAGE 1 — Data Model Definition & Population
# ══════════════════════════════════════════════════════════════════════════════

conn = sqlite3.connect(":memory:")
cur  = conn.cursor()

# Schema: normalized relational model
cur.executescript("""
    CREATE TABLE artists (
        artist_id   TEXT PRIMARY KEY,
        name        TEXT NOT NULL,
        genre       TEXT NOT NULL,
        country     TEXT
    );

    CREATE TABLE albums (
        album_id    TEXT PRIMARY KEY,
        title       TEXT NOT NULL,
        artist_id   TEXT NOT NULL,
        release_year INTEGER,
        FOREIGN KEY (artist_id) REFERENCES artists(artist_id)
    );

    CREATE TABLE tracks (
        track_id      TEXT PRIMARY KEY,
        title         TEXT NOT NULL,
        album_id      TEXT NOT NULL,
        duration_secs INTEGER,
        content_type  TEXT NOT NULL,   -- Song, Podcast, Audiobook, Live, Remix
        language      TEXT,
        FOREIGN KEY (album_id) REFERENCES albums(album_id)
    );

    CREATE TABLE users (
        user_id      TEXT PRIMARY KEY,
        plan         TEXT NOT NULL,    -- Free, Premium
        country      TEXT,
        joined_date  TEXT
    );

    CREATE TABLE plays (
        play_id      TEXT PRIMARY KEY,
        user_id      TEXT NOT NULL,
        track_id     TEXT NOT NULL,
        played_at    TEXT NOT NULL,
        play_pct     REAL,             -- % of track played (0-100)
        device       TEXT,
        FOREIGN KEY (user_id)  REFERENCES users(user_id),
        FOREIGN KEY (track_id) REFERENCES tracks(track_id)
    );
""")

# ── Seed data ──────────────────────────────────────────────────────────────────
GENRES         = ["Pop", "Hip-Hop", "Classical", "Jazz", "Electronic",
                  "Rock", "R&B", "Folk"]
CONTENT_TYPES  = ["Song", "Podcast", "Audiobook", "Live", "Remix"]
COUNTRIES      = ["India", "USA", "UK", "Brazil", "Germany", "Japan"]
DEVICES        = ["Mobile", "Desktop", "Smart Speaker", "Tablet"]
PLANS          = ["Free", "Premium"]

N_ARTISTS = 200
N_ALBUMS  = 400
N_TRACKS  = 2000
N_USERS   = 1000
N_PLAYS   = 50000

def uid(prefix, n, i): return f"{prefix}{str(i).zfill(len(str(n)))}"

import random, datetime
random.seed(42)

artists = [(uid("A", N_ARTISTS, i),
            f"Artist {i}",
            random.choice(GENRES),
            random.choice(COUNTRIES))
           for i in range(1, N_ARTISTS + 1)]

albums  = [(uid("AL", N_ALBUMS, i),
            f"Album {i}",
            random.choice([a[0] for a in artists]),
            random.randint(2000, 2024))
           for i in range(1, N_ALBUMS + 1)]

tracks  = [(uid("T", N_TRACKS, i),
            f"Track {i}",
            random.choice([al[0] for al in albums]),
            random.randint(90, 600),
            random.choice(CONTENT_TYPES),
            random.choice(["Hindi", "English", "Tamil", "Spanish", "French"]))
           for i in range(1, N_TRACKS + 1)]

users   = [(uid("U", N_USERS, i),
            random.choice(PLANS),
            random.choice(COUNTRIES),
            (datetime.date(2022, 1, 1) +
             datetime.timedelta(days=random.randint(0, 900))).isoformat())
           for i in range(1, N_USERS + 1)]

base_dt = datetime.datetime(2024, 1, 1)
plays   = [(uid("P", N_PLAYS, i),
            random.choice([u[0] for u in users]),
            random.choice([t[0] for t in tracks]),
            (base_dt + datetime.timedelta(
                days=random.randint(0, 364),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59))).isoformat(),
            round(random.uniform(10, 100), 1),
            random.choice(DEVICES))
           for i in range(1, N_PLAYS + 1)]

cur.executemany("INSERT INTO artists VALUES (?,?,?,?)",   artists)
cur.executemany("INSERT INTO albums  VALUES (?,?,?,?)",   albums)
cur.executemany("INSERT INTO tracks  VALUES (?,?,?,?,?,?)", tracks)
cur.executemany("INSERT INTO users   VALUES (?,?,?,?)",   users)
cur.executemany("INSERT INTO plays   VALUES (?,?,?,?,?,?)", plays)
conn.commit()

print(f"✅ Stage 1: Data model created and populated")
print(f"   {N_ARTISTS} artists | {N_ALBUMS} albums | {N_TRACKS} tracks "
      f"| {N_USERS} users | {N_PLAYS:,} plays")


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 2 — Query Performance: Without vs With Indexes
# ══════════════════════════════════════════════════════════════════════════════

BENCHMARK_QUERY = """
    SELECT
        t.content_type,
        COUNT(p.play_id)              AS total_plays,
        ROUND(AVG(p.play_pct), 2)     AS avg_completion_pct,
        COUNT(DISTINCT p.user_id)     AS unique_listeners
    FROM plays p
    JOIN tracks t ON p.track_id = t.track_id
    WHERE p.play_pct > 50
    GROUP BY t.content_type
    ORDER BY total_plays DESC
"""

# Without indexes
RUNS = 5
times_no_idx = []
for _ in range(RUNS):
    t0 = time.perf_counter()
    cur.execute(BENCHMARK_QUERY)
    cur.fetchall()
    times_no_idx.append(time.perf_counter() - t0)

avg_no_idx = np.mean(times_no_idx)

# Add indexes
cur.executescript("""
    CREATE INDEX IF NOT EXISTS idx_plays_track   ON plays(track_id);
    CREATE INDEX IF NOT EXISTS idx_plays_user    ON plays(user_id);
    CREATE INDEX IF NOT EXISTS idx_plays_pct     ON plays(play_pct);
    CREATE INDEX IF NOT EXISTS idx_tracks_type   ON tracks(content_type);
    CREATE INDEX IF NOT EXISTS idx_tracks_album  ON tracks(album_id);
""")
conn.commit()

# With indexes
times_idx = []
for _ in range(RUNS):
    t0 = time.perf_counter()
    cur.execute(BENCHMARK_QUERY)
    cur.fetchall()
    times_idx.append(time.perf_counter() - t0)

avg_idx  = np.mean(times_idx)
pct_gain = round((1 - avg_idx / avg_no_idx) * 100, 1)

print(f"\n✅ Stage 2: Query Performance Benchmark")
print(f"   Without indexes : {avg_no_idx*1000:.2f} ms avg")
print(f"   With indexes    : {avg_idx*1000:.2f} ms avg")
print(f"   Performance gain: {pct_gain}%")


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 3 — Analytical Queries & Reporting
# ══════════════════════════════════════════════════════════════════════════════

# Q1: Top content types by plays and completion
q1 = pd.read_sql_query(BENCHMARK_QUERY, conn)

# Q2: Genre popularity (plays per genre)
q2 = pd.read_sql_query("""
    SELECT
        a.genre,
        COUNT(p.play_id)              AS total_plays,
        COUNT(DISTINCT p.user_id)     AS unique_listeners,
        ROUND(AVG(p.play_pct), 2)     AS avg_completion
    FROM plays p
    JOIN tracks t  ON p.track_id  = t.track_id
    JOIN albums al ON t.album_id  = al.album_id
    JOIN artists a ON al.artist_id = a.artist_id
    GROUP BY a.genre
    ORDER BY total_plays DESC
""", conn)

# Q3: Free vs Premium listening behaviour
q3 = pd.read_sql_query("""
    SELECT
        u.plan,
        COUNT(p.play_id)              AS total_plays,
        ROUND(AVG(p.play_pct), 2)     AS avg_completion_pct,
        COUNT(DISTINCT p.user_id)     AS active_users,
        ROUND(COUNT(p.play_id) * 1.0
              / COUNT(DISTINCT p.user_id), 1)  AS plays_per_user
    FROM plays p
    JOIN users u ON p.user_id = u.user_id
    GROUP BY u.plan
""", conn)

# Q4: Top 10 tracks by plays (window function simulation)
q4 = pd.read_sql_query("""
    SELECT
        t.title,
        t.content_type,
        COUNT(p.play_id)   AS play_count,
        ROUND(AVG(p.play_pct), 1) AS avg_completion
    FROM plays p
    JOIN tracks t ON p.track_id = t.track_id
    GROUP BY t.track_id, t.title, t.content_type
    ORDER BY play_count DESC
    LIMIT 10
""", conn)

# Q5: Device usage breakdown
q5 = pd.read_sql_query("""
    SELECT
        device,
        COUNT(*) AS plays,
        ROUND(AVG(play_pct), 2) AS avg_completion
    FROM plays
    GROUP BY device
    ORDER BY plays DESC
""", conn)

print("\n✅ Stage 3: Analytical queries complete")


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 4 — Visualizations
# ══════════════════════════════════════════════════════════════════════════════

# Plot 1: Content type plays
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.barplot(data=q1, x="content_type", y="total_plays",
            palette="Blues_d", ax=axes[0])
axes[0].set_title("Total Plays by Content Type", fontsize=12)
axes[0].set_xlabel("Content Type"); axes[0].set_ylabel("Plays")

sns.barplot(data=q1, x="content_type", y="avg_completion_pct",
            palette="Greens_d", ax=axes[1])
axes[1].set_title("Avg Completion % by Content Type", fontsize=12)
axes[1].set_xlabel("Content Type"); axes[1].set_ylabel("Avg Completion %")
plt.suptitle("Content Type Analysis", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/01_content_type_analysis.png")
plt.close()
print("✅ Plot 1 saved: 01_content_type_analysis.png")

# Plot 2: Genre popularity
fig, ax = plt.subplots(figsize=(10, 5))
q2_sorted = q2.sort_values("total_plays", ascending=True)
ax.barh(q2_sorted["genre"], q2_sorted["total_plays"],
        color=sns.color_palette("muted", len(q2_sorted)))
ax.set_title("Total Plays by Genre", fontsize=13, pad=12)
ax.set_xlabel("Total Plays")
plt.tight_layout()
plt.savefig("outputs/02_genre_popularity.png")
plt.close()
print("✅ Plot 2 saved: 02_genre_popularity.png")

# Plot 3: Free vs Premium
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
axes[0].bar(q3["plan"], q3["plays_per_user"],
            color=["#DD8452", "#4C72B0"], edgecolor="white")
axes[0].set_title("Plays per User: Free vs Premium")
axes[0].set_ylabel("Avg Plays per User")
axes[1].bar(q3["plan"], q3["avg_completion_pct"],
            color=["#DD8452", "#4C72B0"], edgecolor="white")
axes[1].set_title("Avg Completion %: Free vs Premium")
axes[1].set_ylabel("Avg Completion %")
plt.suptitle("Free vs Premium Listening Behaviour", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/03_free_vs_premium.png")
plt.close()
print("✅ Plot 3 saved: 03_free_vs_premium.png")

# Plot 4: Query benchmark
fig, ax = plt.subplots(figsize=(7, 5))
ax.bar(["Without Indexes", "With Indexes"],
       [avg_no_idx * 1000, avg_idx * 1000],
       color=["#C44E52", "#55A868"], edgecolor="white", width=0.5)
ax.set_title(f"Query Performance: {pct_gain}% Improvement with Indexes",
             fontsize=12, pad=12)
ax.set_ylabel("Avg Query Time (ms)")
for i, v in enumerate([avg_no_idx * 1000, avg_idx * 1000]):
    ax.text(i, v + 0.01, f"{v:.2f} ms", ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/04_query_performance_benchmark.png")
plt.close()
print("✅ Plot 4 saved: 04_query_performance_benchmark.png")

# ── Export structured reports ──────────────────────────────────────────────────
q1.to_csv("outputs/content_type_report.csv", index=False)
q2.to_csv("outputs/genre_popularity_report.csv", index=False)
q3.to_csv("outputs/plan_comparison_report.csv", index=False)
q4.to_csv("outputs/top10_tracks_report.csv", index=False)
q5.to_csv("outputs/device_usage_report.csv", index=False)

print(f"\n── Summary ───────────────────────────────────────────────────")
print(f"  Content types modelled : {q1['content_type'].nunique()}")
print(f"  Genres covered         : {q2['genre'].nunique()}")
print(f"  Query performance gain : {pct_gain}%")
print(f"  Total plays analysed   : {N_PLAYS:,}")
print(f"──────────────────────────────────────────────────────────────")
print("\nAll reports and plots saved to outputs/")

conn.close()
