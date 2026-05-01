from flask import Flask, request, jsonify, render_template
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from data_load import load_datasets
from preprocess import preprocessing
from inverted_index import corpus
from search_functions import setup_models
from docid_to_metadata import mapp
from bert_search_module import get_embedding, precompute_embeddings

from config import INDEX_PATH, TOP_K_RESULTS
import shutil
import os

app = Flask(__name__)

# Load dataset and BERT model
combined_df = load_datasets()
index_folder = './lyricsindexer'

if not os.path.exists(index_folder):
    combined_df, INDEX_PATH = corpus(combined_df)

# Load or compute BERT embeddings
embedding_path = 'precomputed_embeddings.pkl'
if os.path.exists(embedding_path):
    print("Loading precomputed BERT embeddings...")
    combined_df = pd.read_pickle(embedding_path)
else:
    print("Precomputed embeddings not found. Generating now...")
    combined_df = precompute_embeddings(combined_df)
    combined_df.to_pickle(embedding_path)
    print("Embeddings computed and saved.")

# Prepare PyTerrier models
bm25_retr, pipeline = setup_models(INDEX_PATH)
docid_to_metadata = mapp(combined_df)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    query = request.args.get('q', '')
    model = request.args.get('model', 'bm25')
    print(f"Received query: {query} with model: {model}")

    if not query:
        return jsonify([])

    clean_query = preprocessing(query)

    if model == 'bm25':
        # BM25 search
        bm25_results = bm25_retr.search(clean_query).reset_index()
        bm25_results = bm25_results[['docid', 'score']].rename(columns={'docid': 'docno', 'score': 'bm25_score'})
        
        # Normalize and assign as final_score
        bm25_results['bm25_score'] = (bm25_results['bm25_score'] - bm25_results['bm25_score'].min()) / (bm25_results['bm25_score'].max() - bm25_results['bm25_score'].min() + 1e-9)
        bm25_results['final_score'] = bm25_results['bm25_score']
        
        merged = bm25_results

    elif model == 'bert':
        # BERT + BM25 fusion
        query_embedding = get_embedding(query).reshape(1, -1)
        combined_df['bert_score'] = combined_df['embedding_vector'].apply(
            lambda x: cosine_similarity([x], query_embedding)[0][0]
        )
        bert_scores = combined_df[['docno', 'bert_score']]

        bm25_results = bm25_retr.search(clean_query).reset_index()
        bm25_results = bm25_results[['docid', 'score']].rename(columns={'docid': 'docno', 'score': 'bm25_score'})
        bm25_results['docno'] = bm25_results['docno'].astype(str)
        bert_scores['docno'] = bert_scores['docno'].astype(str)

        merged = pd.merge(bm25_results, bert_scores, on='docno', how='outer').fillna(0)

        merged['bm25_score'] = (merged['bm25_score'] - merged['bm25_score'].min()) / (merged['bm25_score'].max() - merged['bm25_score'].min() + 1e-9)
        merged['bert_score'] = (merged['bert_score'] - merged['bert_score'].min()) / (merged['bert_score'].max() - merged['bert_score'].min() + 1e-9)
        merged['final_score'] = 0.5 * merged['bm25_score'] + 0.5 * merged['bert_score']

    else:
        return jsonify([])

    merged = merged.sort_values(by='final_score', ascending=False).head(TOP_K_RESULTS)
    merged[['song', 'artist']] = merged['docno'].apply(lambda x: pd.Series(docid_to_metadata.get(str(x), ("Unknown", "Unknown"))))

    return jsonify(merged[['docno', 'song', 'artist', 'final_score']].to_dict(orient='records'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
