import os
import random
import numpy as np
import tensorflow as tf
from tensorflow.keras import Sequential
from tensorflow.keras.layers import Embedding, Dense, SimpleRNN, LSTM, GRU
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
# seed for reproducibility
SEED = 123
os.environ["PYTHONHASHSEED"] = str(SEED)
random.seed(SEED)
np.random.seed(SEED)
tf.random.set_seed(SEED)

# prompts
P1 = "I went to the park the other day with my parents and I"
P2 = ("I hurt my foot the other while playing football with my friends in the park, but I still wanted to keep "
      "playing as I was having a lot of fun. Then I came home and I ate a lot of carbonara that I had "
      "prepared yesterday so now my belly hurts and so does my")
P3 = "Basketball is"

# training corpus
corpus = [
    P1 + " was very calm today",
    P1 + " felt happy in the park",
    P1 + " walked slowly with my parents",
    P2 + " head",
    P2 + " foot",
    P2 + " stomach",
    P3 + " a sport and basketball is fun and basketball is fast and basketball is played with friends "
         "and basketball is played on a court and basketball is a sport and basketball is fun",
    P3 + " fun and fast and basketball is a sport and basketball is played with friends in the park "
         "and basketball is fun and basketball is fast",
]

# tokenize
tokenizer = Tokenizer(lower=True, oov_token="<unk>")
tokenizer.fit_on_texts(corpus)
word_index = tokenizer.word_index
index_word = {v: k for k, v in word_index.items()} # reverse mapping from id to word
vocab_size = len(word_index) + 1
SEQ_LEN = 5

def build_next_word_dataset(texts, seq_len):
    xs, ys = [], []
    for t in texts:
        tokens = tokenizer.texts_to_sequences([t])[0]
        for i in range(1, len(tokens)):
            start = max(0, i - seq_len)
            context = tokens[start:i]
            context = pad_sequences([context], maxlen=seq_len, padding="pre")[0] # pad context to seq_len
            target = tokens[i]
            xs.append(context)
            ys.append(target)
    return np.array(xs, dtype=np.int32), np.array(ys, dtype=np.int32) 

X, y = build_next_word_dataset(corpus, SEQ_LEN)

# model params
EMB_DIM = 32
UNITS = 64
EPOCHS = 60
BATCH = 16

def make_model(kind):
    model = Sequential()
    model.add(Embedding(input_dim=vocab_size, output_dim=EMB_DIM, input_length=SEQ_LEN)) # embedding layer to learn word representations
    if kind == "rnn":
        model.add(SimpleRNN(UNITS))
    elif kind == "lstm":
        model.add(LSTM(UNITS))
    elif kind == "gru":
        model.add(GRU(UNITS))
    else:
        raise ValueError("kind must be: rnn | lstm | gru")
    model.add(Dense(vocab_size, activation="softmax"))
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy")
    return model

def generate_words(model, prompt, n_words):
    out = prompt.strip()
    for _ in range(n_words):
        seq = tokenizer.texts_to_sequences([out])[0]
        seq = pad_sequences([seq], maxlen=SEQ_LEN, padding="pre")
        probs = model.predict(seq, verbose=0)[0] #  probabilities of the next word
        next_id = int(np.argmax(probs)) # the most probable next word id
        out += " " + index_word.get(next_id, "<unk>") # append the predicted word to the output, if id not found use <unk>
    return out

tests = [
    ("1) +5 words", P1, 5),
    ("2) +1 word", P2, 1),
    ("3) +50 words", P3, 50),
]

# train and test each model
for kind in ["rnn", "lstm", "gru"]:
    print(f"ARCHITECTURE: {kind.upper()}")
    model = make_model(kind)
    model.fit(X, y, epochs=EPOCHS, batch_size=BATCH, verbose=0)
    for title, prompt, n in tests:
        print(title)
        print(generate_words(model, prompt, n_words=n))