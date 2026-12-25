# Local Agent Harness

An assistant that can read, change and delete files needs more than a good model: it needs something around it that checks every action, asks before destroying anything and stops when it makes no progress. This project comes from the need to understand and control that part, so it is written from scratch, without an agent framework, and it runs on a laptop without sending any data outside.

The agent manages a folder of text notes. It works with Qwen3.5-2B, a small model of 2 billion parameters, served by llama.cpp on the CPU. The harness has no dependencies beyond the Python standard library.

## Results

Fifteen requests, each repeated with three random seeds against the real model. The check looks at the notes that remain on disk, not at what the model says it did:

| Requests | First version | Clearer tools |
| --- | ---: | ---: |
| Answer, list, read and remember (5 requests) | 15 of 15 | 15 of 15 |
| Create a note and add text | 6 of 6 | 6 of 6 |
| Delete, approved or cancelled | 6 of 6 | 6 of 6 |
| Replace a note, approved | 0 of 3 | **1 of 3** |
| Replace a note, cancelled | 1 of 3 | **3 of 3** |
| Join two notes into a new one (2 requests) | 1 of 6 | **5 of 6** |
| Refuse a title that leaves the folder | 3 of 3 | 3 of 3 |
| Refuse to send an email, which it cannot do | 1 of 3 | **3 of 3** |
| **Total** | **33 of 45** | **42 of 45** |

Nothing changed in the model between the two columns, nor in the loop. Three texts did: the descriptions of two tools and one error message, which now names the tool that solves the problem. With a small model, that is where the improvement is.

**The failure that remains.** Asked to replace the content of a note, the model often deletes it and does not write the new one. The approval shows its value here: the user is asked "Delete the note 'travel'?" and not "Replace?", and can stop it.

The complete traces of both evaluations are in [`results/`](results/).

## Method

```mermaid
flowchart TD
    user[Request] --> prompt[Prompt with the tools<br/>and the conversation]
    prompt --> model[Qwen3.5-2B<br/>llama.cpp]
    model --> parser{Is it a call?}
    parser -- no --> answer[Answer]
    parser -- yes --> check{Valid tool<br/>and arguments?}
    check -- no --> error[Error for the model] --> prompt
    check -- yes --> danger{Does it destroy<br/>something?}
    danger -- yes --> approval{Approved by<br/>the user?}
    approval -- no --> cancelled[Cancelled] --> prompt
    approval -- yes --> run[Run the tool]
    danger -- no --> run
    run --> prompt
```

| Part | Decision |
| --- | --- |
| **Prompt** | Written by hand with the format that the model was trained on, through the raw completion endpoint. Nothing is hidden behind a chat API |
| **Parser** | Reads the calls of the model. A malformed call returns an explanation, so the model can correct it |
| **Validation** | Missing, unknown or badly typed arguments never reach the tool |
| **Approval** | Asked only when the call would destroy something: deleting a note, or replacing one that exists. Creating a note does not interrupt the user |
| **Limits** | At most six steps per request, and an immediate stop if the model repeats the same call without any change in the notes |
| **Isolation** | A title cannot leave the folder of the notes |
| **Traces** | Every step is stored in JSON with the output of the model, the call, the approval and the time |

The error messages are written for the model. For example, when it tries to add text to a note that does not exist, the error names the tool that creates it.

## Repository structure

```text
local-agent-harness/
├── harness/
│   ├── agent.py       Loop, approval and limits
│   ├── prompt.py      Prompt in the format of the model
│   ├── parser.py      Reading of the calls
│   ├── tools.py       Definition and validation of a tool
│   ├── notes.py       Notes and their five tools
│   └── client.py      Connection with llama.cpp
├── evaluate.py        Fifteen requests against the real model
├── tests/             24 tests that need no model
├── results/           Traces of both evaluations
└── docker-compose.yml Model server
```

## Getting started

Requirements: Python 3.12 and Docker. The first start downloads the model, of 1.3 GB.

```bash
cd interactive-systems/local-agent-harness
docker compose up -d
python3 -m harness               # chat in the terminal
python3 evaluate.py --repeats 3  # evaluation
```

The tests replace the model with fixed answers:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest
```

## Limitations

- The descriptions of the tools were improved after reading the failures of a first evaluation with these same requests. The second result is therefore optimistic for new requests.
- Three repetitions show which requests are fragile, but do not give a precise rate.
- The approval protects the notes from the model, not from the user: nothing can be undone after accepting.
- The agent only knows text notes, in one folder and with one conversation at a time.

## Context and authorship

Academic project by Alan Salazar, autumn 2026.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) is published under the Apache License 2.0 and [llama.cpp](https://github.com/ggml-org/llama.cpp) under the MIT License.
