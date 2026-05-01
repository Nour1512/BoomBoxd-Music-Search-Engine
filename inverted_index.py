import pandas as pd
import pyterrier as pt
import os
from preprocess import preprocessing

index_path = r"D:\Uni\Year_2_sem_2\IR_final_proj\lyricsindexer"

def corpus(combined_df):
    if not pt.java.started():
        pt.java.init()

    combined_df['processed_lyrics'] = combined_df['lyrics'].apply(preprocessing)
    combined_df['processed_song'] = combined_df['song'].apply(preprocessing)
    combined_df['processed_artist'] = combined_df['artist'].apply(preprocessing)

    combined_df['docno'] = combined_df.index.astype(str)

    combined_df['processed_all_text'] = "Document no: " + combined_df['docno'] + \
                                        " Song Name: " + combined_df['processed_song'] + \
                                        " Artist Name: " + combined_df['processed_artist'] + \
                                        " Song Lyrics: " + combined_df['processed_lyrics']
    corpus = combined_df['processed_all_text'].tolist()

    with open("songs_second_file.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(corpus))
    print("Corpus created successfully!")

    corpus_df = pd.read_csv("songs_second_file.txt", header=None, names=["text"])
    corpus_df["docno"] = corpus_df.index.astype(str)
    corpus_df = corpus_df[["docno", "text"]]

    # Ensure the index directory exists
    if not os.path.exists(index_path):
        os.makedirs(index_path)

    indexer = pt.DFIndexer(index_path, overwrite=True)
    indexer_ref = indexer.index(corpus_df['text'], corpus_df['docno'])

    index = pt.IndexFactory.of(index_path)


    return combined_df , index_path
