from ollama_utilities.send_prompt import chat_with_tools, get_message, get_response
from rag.finnhub_tools import AVAILABLE_TOOLS, TOOL_SCHEMA
from text_embeddings.search_by_embeddings import search

import time


def format_prompt(prompt, retrieved_documents, k):
  """Build the final prompt from retrieved documents."""
  prompt_sections = [f"Question: {prompt}", "---", "Retrieved financial context:"]
  documents = retrieved_documents.get("text", []) if retrieved_documents else []
  document_ids = retrieved_documents.get("finqa_id", []) if retrieved_documents else []

  for idx, document in enumerate(documents[:k], start=1):
    document_id = document_ids[idx - 1] if idx - 1 < len(document_ids) else "unknown"
    truncated = document[:1500]
    if len(document) > 1500:
      truncated += "\n[... document truncated]"
    prompt_sections.append(
      f"### Document {idx} (FinQA ID: {document_id})\n{truncated}"
    )

  if not documents:
    prompt_sections.append("No relevant financial evidence was retrieved.")

  prompt_sections.append("---")
  return "\n\n".join(prompt_sections)

def generate(formatted_prompt, SYS_PROMPT, payload, url, headers):
  request_payload = {
      **payload,
      'messages': [
          {'role': 'system', 'content': SYS_PROMPT},
          {'role': 'user', 'content': formatted_prompt},
      ],
  }
  message = chat_with_tools(url, headers, request_payload, [TOOL_SCHEMA], AVAILABLE_TOOLS)
  return message

def rag_chatbot(ST, data, SYS_PROMPT, prompt, k, payload, url, headers):
  if k > 0:
    last = time.time()
    _, retrieved_documents = search(ST, data, prompt, k)
    print(time.time()-last, "search time")

  else:
    retrieved_documents = None

  last = time.time()
  formatted_prompt = format_prompt(prompt, retrieved_documents, k)
  print(time.time()-last, "fomatting time")

  last = time.time()  
  text_generated = generate(formatted_prompt, SYS_PROMPT, payload, url, headers)
  print(time.time()-last, "generate time")

  return text_generated