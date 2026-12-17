

import os
import math
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Load API key from the main project .env
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found in the main project .env file."
    )

client = genai.Client(api_key=API_KEY)

EMBEDDING_MODEL = "gemini-embedding-001"
GENERATION_MODEL = "gemini-3.5-flash-lite"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def split_into_chunks(text):
    """Split text into overlapping chunks."""

    text = text.strip()
    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def create_embeddings(texts):
    """Generate embeddings for text."""

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts
    )

    return [item.values for item in response.embeddings]


def cosine_similarity(vector_a, vector_b):
    """Calculate cosine similarity."""

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


def build_knowledge_base(text):
    """Build a knowledge base from one document."""

    return build_knowledge_base_from_documents([
        {"name": "Document", "text": text}
    ])


def build_knowledge_base_from_documents(documents):
    """Build a knowledge base from multiple documents."""

    knowledge_base = []

    for document in documents:

        chunks = split_into_chunks(document["text"])

        if not chunks:
            continue

        embeddings = create_embeddings(chunks)

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings),
            start=1
        ):
            knowledge_base.append({
                "text": chunk,
                "embedding": embedding,
                "source": document["name"],
                "chunk_number": index
            })

    return knowledge_base


def retrieve_relevant_chunks(question, knowledge_base, top_k=3):
    """Retrieve relevant chunks from all documents."""

    if not knowledge_base:
        return []

    question_embedding = create_embeddings([question])[0]
    scored_chunks = []

    for item in knowledge_base:

        score = cosine_similarity(
            question_embedding,
            item["embedding"]
        )

        scored_chunks.append({
            "text": item["text"],
            "source": item["source"],
            "chunk_number": item["chunk_number"],
            "score": score
        })

    scored_chunks.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_chunks[:top_k]


def answer_question(question, knowledge_base):
    """Answer using retrieved document context and return evidence."""

    relevant_chunks = retrieve_relevant_chunks(
        question,
        knowledge_base
    )

    if not relevant_chunks:
        return {
            "answer": "No relevant information found in the uploaded documents.",
            "sources": [],
            "context": ""
        }

    prompt_context = "\n\n".join(
        f"Source: {item['source']}\n"
        f"Section: {item['chunk_number']}\n"
        f"Content: {item['text']}"
        for item in relevant_chunks
    )

    evaluation_context = "\n\n".join(
        item["text"] for item in relevant_chunks
    )

    prompt = f"""
Answer using ONLY the provided document context.

Do not invent information.

If the answer is unavailable, say:
"The uploaded documents do not contain this information."

DOCUMENT CONTEXT:
{prompt_context}

QUESTION:
{question}

Give a clear and accurate answer.
"""

    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt
    )

    sources = [
        {
            "document": item["source"],
            "section": item["chunk_number"]
        }
        for item in relevant_chunks
    ]

    return {
        "answer": response.text or "",
        "sources": sources,
        "context": evaluation_context
    }
