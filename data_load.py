import pandas as pd
import os
from config import DATA_DIR

def load_datasets():
    df = pd.read_csv(os.path.join(DATA_DIR, "topSongsLyrics1950_2019.csv"))
    df.drop(columns=['year'], inplace=True)
    df.dropna(axis = 0 , inplace=True)

    df2 = pd.read_csv(os.path.join(DATA_DIR, "One_Direction_Proper_Dataset.csv"))
    df2.rename(columns={'Song': 'song', 'Artist(s)': 'artist', 'Lyrics': 'lyrics'}, inplace=True)
    df2.drop(columns=['Writer(s)', 'S.No.', 'Album(s)', 'Year'], inplace=True)

    df3 = pd.read_csv(os.path.join(DATA_DIR, "song_df_normalised.csv"))
    df3.rename(columns={'track_name': 'song', 'track_artist': 'artist'}, inplace=True)
    df3.drop(columns=[
        'track_album_name', 'track_popularity', 'playlist_name', 'playlist_genre',
        'playlist_subgenre', 'danceability', 'energy', 'key', 'loudness',
        'mode', 'speechiness', 'acousticness', 'instrumentalness', 'liveness',
        'valence', 'tempo', 'language', 'sentiment', 'song_artist', 'links'
    ], inplace=True)

    df4 = pd.read_csv(os.path.join(DATA_DIR, "Spotify_Million_Song_Dataset_exported.csv"))
    df4.rename(columns={'text': 'lyrics'}, inplace=True)
    df4.drop(columns=['link'], inplace=True)

    combined_df = pd.concat([df, df2, df3, df4], axis=0, ignore_index=True)
    return combined_df


