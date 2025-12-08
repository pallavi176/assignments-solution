import os
import json
import numpy as np

OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
use_openai = bool(OPENAI_KEY)

if use_openai:
    try:
        import openai

        openai.api_key = OPENAI_KEY
    except Exception:
        use_openai = False


def generate_feedback(title: str, student: str, content: str) -> str:
    """Generate constructive feedback for an assignment. If OpenAI key present, call OpenAI Chat API, otherwise return a simple heuristic feedback."""
    prompt = (
        f"You are a helpful tutor. Provide constructive, specific feedback for the following student assignment."
        f" Return suggestions to improve, highlight strengths, and give a short action list.\n\n"
        f"Title: {title}\nStudent: {student}\nContent:\n{content}\n"
    )

    if use_openai:
        try:
            resp = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert educator providing constructive feedback."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=512,
            )
            return resp.choices[0].message.content.strip()
        except Exception:
            pass

    # Fallback simple feedback
    feedback_lines = [
        "Ogólne wrażenie: dobrze sformułowane zadanie.",
    ]
    if len(content) < 200:
        feedback_lines.append("Uwaga: treść jest krótka — rozważ rozszerzenie argumentacji i przykładów.")
    if "summary" in content.lower() or "wniosek" in content.lower():
        feedback_lines.append("Dobra struktura: spróbuj dodać więcej szczegółowych przykładów.")
    feedback_lines.append("Sugestie:\n- Doprecyzuj cel\n- Dodaj przykłady\n- Sprawdź formatowanie")
    return "\n".join(feedback_lines)


def embed_text(text: str):
    """Return embedding vector (list). Uses OpenAI embeddings when available, otherwise a deterministic hash-based vector."""
    if use_openai:
        try:
            resp = openai.Embedding.create(input=text, model="text-embedding-3-small")
            return resp.data[0].embedding
        except Exception:
            pass

    # fallback: deterministic pseudo-embedding using numpy hashing
    vec = np.frombuffer(np.random.RandomState(abs(hash(text)) % (2 ** 31)).randn(256), dtype=float)
    return vec.tolist()


def cosine_sim(a, b):
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    if a.size == 0 or b.size == 0:
        return 0.0
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)
