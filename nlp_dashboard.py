import streamlit as st
import pandas as pd
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from textblob import TextBlob
import spacy
import os
import glob
from itertools import islice

# --- Load spaCy model ---
try:
    nlp = spacy.load("en_core_web_sm")
except:
    st.error("Model spaCy belum terinstal. Jalankan:\npython -m spacy download en_core_web_sm")
    st.stop()

st.set_page_config(page_title="NLP Dashboard", layout="wide")
st.title("Dashboard Analisis Headline")

# --- Load Dataset ---
os.makedirs("data", exist_ok=True)
files = sorted(glob.glob("data/headlines_*.csv"), reverse=True)

df = None

if files:
    pilih = st.selectbox("Pilih dataset:", [os.path.basename(f) for f in files])
    df = pd.read_csv(os.path.join("data", pilih))
else:
    st.warning("Belum ada dataset. Upload CSV:")
    uploaded = st.file_uploader("Unggah dataset", type=["csv"])
    if uploaded:
        df = pd.read_csv(uploaded)

if df is None:
    st.stop()

st.subheader("Contoh Data")
st.dataframe(df.head())

# --- Tokenisasi ---
all_text = " ".join(df["Headline"].astype(str))
doc = nlp(all_text)

tokens = [token.text.lower() for token in doc if token.is_alpha and not token.is_stop]

# --- Frekuensi Kata ---
freq = Counter(tokens)
freq_df = pd.DataFrame(freq.most_common(15), columns=["Kata", "Frekuensi"])

st.subheader("Frekuensi Kata Teratas")
st.bar_chart(freq_df.set_index("Kata"))

# --- Bigram ---
st.subheader("Bigram (Frasa Dua Kata)")

bigrams = zip(tokens, islice(tokens, 1, None))
bigram_freq = Counter([" ".join(bg) for bg in bigrams])
bigram_df = pd.DataFrame(bigram_freq.most_common(10), columns=["Frasa", "Frekuensi"])
st.dataframe(bigram_df)

# --- Sentimen ---
st.subheader("Analisis Sentimen")
df["Sentimen"] = df["Headline"].apply(lambda x: TextBlob(x).sentiment.polarity)
st.line_chart(df["Sentimen"])
st.metric("Rata-rata Sentimen", f"{df['Sentimen'].mean():.3f}")

# --- NER ---
st.subheader("Entity Recognition")
sample_text = " ".join(df["Headline"].head(10))
doc_sample = nlp(sample_text)

entities = [(ent.text, ent.label_) for ent in doc_sample.ents]
if entities:
    st.dataframe(pd.DataFrame(entities, columns=["Entity", "Label"]))
else:
    st.info("Tidak ada entitas yang terdeteksi.")

# --- WordCloud ---
st.subheader("WordCloud")
wc = WordCloud(width=800, height=400, background_color="white").generate(" ".join(tokens))

fig, ax = plt.subplots(figsize=(10, 6))
ax.imshow(wc, interpolation="bilinear")
ax.axis("off")
st.pyplot(fig)

# --- Statistik ---
st.subheader("Statistik Dataset")
st.write(f"Total headline: {len(df)}")
st.write(f"Kata unik: {len(set(tokens))}")
