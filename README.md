# 🎧 BoomBoxd — Lyrics-Based Music Search Engine

BoomBoxd is an Information Retrieval system that lets users search for songs using **natural language queries** — including lyrics, artist names, or song titles. It combines classical IR techniques with modern semantic search to deliver fast and relevant results, complete with album art and 30-second audio previews via the Deezer API.

---

##  Features

- **Dual Search Modes**
  - **BM25** — Fast classical term-based retrieval using PyTerrier
  - **BERT + BM25 Fusion** — Semantic search using `bert-base-uncased` embeddings, score-fused with BM25 for improved relevance
- **Query Expansion** — RM3 pseudo-relevance feedback for richer query understanding
- **Text Preprocessing Pipeline** — Lowercasing, stopword removal, stemming (NLTK + PorterStemmer)
- **Inverted Index** — Built with PyTerrier's `DFIndexer` over a large song corpus
- **Deezer API Integration** — Results are enriched with album art and 30-second audio previews
- **Voice Search** — Browser-native speech recognition for hands-free querying
- **Dark / Light Theme Toggle**
- **Precomputed BERT Embeddings** — Cached to disk as a `.pkl` file for fast startup

---

##  Dataset

The system indexes songs from four combined datasets. Two are included in this repo, and two must be downloaded separately due to their size.

| Dataset | Size | Status | Description |
|---|---|---|---|
| `One_Direction_Proper_Dataset.csv` | 184 KB | ✅ Included | One Direction discography with lyrics |
| `topSongsLyrics1950_2019.csv` | 1.3 MB | ✅ Included | Top charting songs with lyrics (1950–2019) |
| `song_df_normalised.csv` | 35 MB | ⬇️ Download | Spotify song dataset with lyrics |
| `Spotify_Million_Song_Dataset_exported.csv` | 70 MB | ⬇️ Download | Spotify Million Song dataset |

### Downloading the large datasets

1. Download `song_df_normalised.csv` from [Kaggle — Spotify Songs with Lyrics](https://www.kaggle.com/datasets/deepshah16/song-lyrics-dataset)
2. Download `Spotify_Million_Song_Dataset_exported.csv` from [Kaggle — Spotify Million Song Dataset](https://www.kaggle.com/datasets/notshrirang/spotify-million-song-dataset)
3. Place both files inside the `data/` folder before running the app

All four datasets are merged automatically into a unified corpus at startup.

---

##  Architecture

```
User Query
    │
    ▼
Preprocessing (lowercase → remove punctuation/URLs/digits → tokenize → stopword removal → stemming)
    │
    ├── BM25 Mode ──────────────────────────────── PyTerrier BM25 Retrieval
    │                                                      │
    └── BERT+BM25 Mode ─── BERT Embeddings (cosine sim) ──┤
                                                           │
                                              Score Normalization + Fusion (0.5 / 0.5)
                                                           │
                                                   Top-K Results
                                                           │
                                               Deezer API Enrichment
                                                           │
                                              Album Art + Audio Preview
```

---

##  Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| IR Framework | PyTerrier |
| Semantic Search | HuggingFace Transformers (`bert-base-uncased`), PyTorch |
| Text Processing | NLTK (stopwords, tokenizer, PorterStemmer) |
| Data Handling | Pandas, scikit-learn |
| Frontend | HTML, CSS, Vanilla JavaScript |
| Music Data | Deezer API (JSONP) |

---

##  Project Structure

```
BoomBoxd/
├── app.py                    # Flask app & search routes
├── bert_search_module.py     # BERT embedding generation & batch processing
├── inverted_index.py         # Corpus building & PyTerrier indexing
├── search_functions.py       # BM25, TF-IDF, RM3 model setup
├── preprocess.py             # Text normalization pipeline
├── data_load.py              # Dataset loading & merging
├── docid_to_metadata.py      # Doc ID → song/artist mapping
├── config.py                 # Shared configuration constants
├── data/                     # Song datasets (CSV)
├── lyricsindexer/            # Pre-built PyTerrier index files
├── precomputed_embeddings.pkl # Cached BERT embeddings
├── static/
│   ├── app.js                # Search logic, Deezer API, voice input
│   └── style.css             # Dark/light theme styling
└── templates/
    └── index.html            # Main UI
```

---

##  Getting Started

### Prerequisites

- Python 3.10+
- Java (required by PyTerrier)

### Installation

```bash
git clone https://github.com/Nour1512/BoomBoxd-Music-Search-Engine.git
cd boomboxd
pip install -r requirements.txt
```

### Run

```bash
python app.py
```

Then open [http://localhost:5000](http://localhost:5000) in your browser.

> **Note:** On first run (if no pre-built index or embeddings exist), the app will build the PyTerrier index and compute BERT embeddings, which may take several minutes depending on your hardware.

### Requirements

```
flask
pandas
scikit-learn
pyterrier
transformers
torch
nltk
tqdm
```

---

##  Search Modes

| Mode | How It Works |
|---|---|
| **BM25** | Query is preprocessed and retrieved using BM25 term matching against the inverted index. Scores are min-max normalized. |
| **BERT + BM25** | Query is encoded with BERT and compared to precomputed song embeddings via cosine similarity. BERT and BM25 scores are each normalized then averaged (50/50 fusion) for the final ranking. |

---

##  UI Overview

- Type a song name, lyric snippet, or artist into the search bar
- Optionally click 🎤 to use voice search
- Results appear as cards with album cover, track name, artist, and a 30-second Deezer preview player
- Toggle between 🌙 dark and ☀️ light mode

---

## 📌 Notes

- The `lyricsindexer/` folder and `precomputed_embeddings.pkl` are large binary files. For a fresh setup, delete them and the app will regenerate them on startup.
- The Deezer API is accessed client-side via JSONP — no API key is needed.
- Voice search uses the browser's built-in Web Speech API (Chrome recommended).

---

## 👥 Authors

Built as a final project for an Information Retrieval course.
