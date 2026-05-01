# # bert_search_module.py
from transformers import BertTokenizer, BertModel
import torch
from data_load import load_datasets
from tqdm import tqdm

# Initialize the tokenizer and model
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
model = BertModel.from_pretrained('bert-base-uncased')

def get_embedding(text):
    inputs = tokenizer(text, return_tensors='pt', truncation=True, padding=True)
    with torch.no_grad():
        outputs = model(**inputs)
    return outputs.last_hidden_state.mean(dim=1).squeeze().numpy()




device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = model.to(device)

def batch_embed(texts, batch_size=32):
    embeddings = []
    for i in tqdm(range(0, len(texts), batch_size), desc="Embedding"):
        batch = texts[i:i+batch_size]
        inputs = tokenizer(batch.tolist(), return_tensors='pt', truncation=True, padding=True, max_length=128)
        inputs = {key: val.to(device) for key, val in inputs.items()}
        with torch.no_grad():
            outputs = model(**inputs)
        batch_embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
        embeddings.extend(batch_embeddings)
    return embeddings




def precompute_embeddings(combined_df):

    combined_df['combined'] = combined_df['song'].fillna('') + ' ' + combined_df['artist'].fillna('')
    combined_df['embedding_vector'] = combined_df['combined'].apply(get_embedding)
    combined_df.to_pickle('precomputed_embeddings.pkl')
    return combined_df

# Save precomputed embeddings
def generate_and_save_embeddings():
    df = load_datasets()
    df = precompute_embeddings(df)
    df.to_pickle('precomputed_embeddings.pkl')
    return df

