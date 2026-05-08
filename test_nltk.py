import nltk
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('vader_lexicon', quiet=True)

print("=== PUNTO A ===")
from nltk.tokenize import word_tokenize, sent_tokenize
texto = "Hola, este es un ejemplo simple. ¡Bienvenido al mundo de NLTK!"
tokens_palabras = word_tokenize(texto)
print("Tokenización de palabras:", tokens_palabras)
tokens_oraciones = sent_tokenize(texto)
print("Tokenización de oraciones:", tokens_oraciones)

print("\n=== PUNTO B ===")
from nltk.corpus import stopwords
stop_words = set(stopwords.words('spanish'))
tokens_filtrados = [word for word in tokens_palabras if word.lower() not in stop_words]
print("Tokens después de eliminar stopwords:", tokens_filtrados)

print("\n=== PUNTO C (Ejemplo Stemming) ===")
from nltk.stem import PorterStemmer
stemmer = PorterStemmer()
palabras = ["running", "ran", "runs", "runner"]
raices = [stemmer.stem(w) for w in palabras]
print("Stemming (Porter):", raices)

print("\n=== PUNTO 5 ===")
from nltk.sentiment import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()
oracion_sentimiento = "Este producto es increíblemente bueno y útil."
sentimiento = sia.polarity_scores(oracion_sentimiento)
print("Análisis de sentimientos:", sentimiento)
