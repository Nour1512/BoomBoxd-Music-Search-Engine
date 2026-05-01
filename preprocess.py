import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer

nltk.download('stopwords')
nltk.download('punkt')
nltk.download('punkt_tab')

stop_words=stopwords.words('english')

stemmer = PorterStemmer()

def preprocessing(text):
  text = text.lower()
  text = re.sub(r'[^\w\s]' , '' , text)
  text = re.sub(r'http\S+' , '' , text)
  text = re.sub(r'\d+' , '' , text)
  text = re.sub(r'\s+' , ' ' , text).strip()
  text = re.sub(r'\[.*?\]', '', text)

  tokens = word_tokenize(text)

  processed_tokens = [stemmer.stem(word) for word in tokens if word not in stop_words]

  return ' '.join(processed_tokens)