# Next-Word Generation with Recurrent Networks

Comparison of three recurrent layers (SimpleRNN, LSTM and GRU) in a next-word model written with Keras and TensorFlow. The corpus consists of eight handwritten sentences that begin with the prompts used in the test, so the practice shows how the models work and fail, not their ability to generalise.

## Model

| Element | Value |
| --- | --- |
| Context | Five previous words |
| Network | Embedding of 32, one recurrent layer of 64 units, softmax over the vocabulary |
| Training | Adam, 60 epochs, batches of 16 |
| Generation | Greedy: the most probable word at each step |

## Results

The assessment is qualitative. According to the report, the three networks give the same continuation for the two short prompts. In the 50-word continuation of "Basketball is", all of them repeat phrases of the corpus, and the LSTM remains in the loop "basketball is played on friends". Greedy decoding and the small corpus explain the repetition. No loss, perplexity or validation metric was recorded.

## Getting started

```bash
cd advanced-machine-learning/optimization-rl-sequences/sequence-modeling
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

The script was run with TensorFlow 2.22 and Keras 3.16. The generated text varies with the library version, although the seed is fixed.

`advanced-machine-learning-assessment-2-sequence-modeling.pdf` contains the report of this individual practice, by Alan Ariel Salazar.
