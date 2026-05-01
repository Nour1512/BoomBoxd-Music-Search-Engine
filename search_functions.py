import pandas as pd
import pyterrier as pt
from inverted_index import index_path

def setup_models(indexer_ref):
    index = pt.IndexFactory.of(index_path)

    tfidf_retr = pt.BatchRetrieve(index, controls={"wmodel": "TF_IDF"})
    bm25_retr = pt.BatchRetrieve(index, controls={"wmodel": "BM25"})
    rm3 = pt.rewrite.RM3(index, fb_terms=10, fb_docs=100)
    pipeline = tfidf_retr >> rm3 >> bm25_retr

    return bm25_retr, pipeline


def expanded_search2(query, preprocess, pipeline, bm25, docid_to_metadata, top_k=5):
    clean_query = preprocess(query)
    original_results = bm25.search(clean_query).head(top_k)

    expanded_query_row = pipeline.search(clean_query).iloc[0]
    expanded_query = ' '.join(expanded_query_row['query'].split()[1:])
    expanded_results = bm25.search(expanded_query).head(top_k)
    

    after_docids = []
    after_songs = []
    after_artists = []

    max_len = max(len(original_results), len(expanded_results))  # Get the maximum length


    # Fill in expanded results with potential padding
    for i in range(max_len):
        try:
            row = expanded_results.iloc[i]  # Use iloc for index-based access
            docid = row['docid']
            title, artist = docid_to_metadata.get(str(docid), ("Unknown", "Unknown"))
            after_docids.append(docid)
            after_songs.append(title)
            after_artists.append(artist)
        except IndexError:  
            after_docids.append(None)
            after_songs.append(None)
            after_artists.append(None)

    results_df = pd.DataFrame({

        'After DocID': after_docids,
        'After Song': after_songs,
        'After Artist': after_artists
    })

    return results_df