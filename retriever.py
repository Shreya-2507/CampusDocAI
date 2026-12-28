import json
import re
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading retrieval system...")

model = SentenceTransformer(MODEL_NAME)

with open("chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)

embeddings = np.load("embeddings.npy")

if len(chunks) != len(embeddings):
    raise ValueError("Chunks and embeddings do not match!")

SEMESTER_PATTERNS = {
    1: r"\b(?:first|1|one|i)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:first|1|one|i)\b",
    2: r"\b(?:second|2|two|ii)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:second|2|two|ii)\b",
    3: r"\b(?:third|3|three|iii)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:third|3|three|iii)\b",
    4: r"\b(?:fourth|4|four|iv)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:fourth|4|four|iv)\b",
    5: r"\b(?:fifth|5|five|v)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:fifth|5|five|v)\b",
    6: r"\b(?:sixth|6|six|vi)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:sixth|6|six|vi)\b",
    7: r"\b(?:seventh|7|seven|vii)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:seventh|7|seven|vii)\b",
    8: r"\b(?:eighth|8|eight|viii)\s*(?:semester|sem|semister)\b|\b(?:semester|sem|semister)\s*(?:eighth|8|eight|viii)\b",
}

ROMAN_NUMERALS = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"]


def detect_semester(question):
    query = question.lower()

    for number, pattern in SEMESTER_PATTERNS.items():
        if re.search(pattern, query):
            return number

    return None


def detect_course_title(question):
    query = question.lower()

    known_courses = [
        "applied ai",
        "introduction to data analytics and visualisation",
        "introduction to data analytics and visualization",
        "introduction to data mining",
        "techniques of data mining",
        "introduction to iot and embedded computing",
    ]

    for course in known_courses:
        if course in query:
            return course

    return None


def retrieve(question, top_k=5):

    question_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )[0]

    semantic_scores = np.dot(embeddings, question_embedding)

    stop_words = {
        "what", "is", "are", "the", "a", "an", "in",
        "of", "for", "to", "how", "many", "much",
        "does", "do", "can", "i", "we", "it", "and",
        "from", "on", "with", "tell", "me", "about",
        "show", "please"
    }

    query_words = set(re.findall(r"\b\w+\b", question.lower()))
    query_words -= stop_words

    semester = detect_semester(question)
    course_title = detect_course_title(question)

    # Find pages containing the matching course title.
    course_heading_pages = set()

    if course_title:
        for chunk in chunks:
            text = chunk["text"].lower()

            if course_title in text and "course title" in text:
                course_heading_pages.add(
                    (chunk.get("document"), chunk["page"])
                )

    final_scores = []

    for i, chunk in enumerate(chunks):

        text = chunk["text"].lower()

        text_words = set(re.findall(r"\b\w+\b", text))

        common_words = query_words.intersection(text_words)

        keyword_score = len(common_words) / max(len(query_words), 1)

        score = (
            0.65 * float(semantic_scores[i])
            + 0.35 * keyword_score
        )

        # Existing semester-specific boost
        if semester:
            roman = ROMAN_NUMERALS[semester].lower()
            heading_pattern = rf"\bsemester\s+{roman}\b"

            if re.search(heading_pattern, text):
                score += 0.25

                if "course code" in text and "course title" in text:
                    score += 0.20

                if "credit" in text and "s. no." in text:
                    score += 0.10

        # New course-title matching boost
        if course_title:

            if course_title in text:
                score += 0.50

            # Prioritise the course description and content
            if course_title == "applied ai":
                if (
                    "speech analytics" in text
                    or "graph analytics" in text
                    or "image analytics" in text
                    or "video analytics" in text
                    or "natural language processing" in text
                ):
                    score += 0.35

            # Course content may continue on the following PDF page.
            if (
                chunk.get("document"),
                chunk["page"] - 1
            ) in course_heading_pages:
                score += 0.75

        final_scores.append(score)

    ranked_indices = np.argsort(final_scores)[::-1]

    results = []
    used_indices = set()

    for index in ranked_indices:

        if index in used_indices:
            continue

        chunk = chunks[index]

        document = chunk.get("document", "Unknown document")
        page = chunk["page"]
        text = chunk["text"]

        used_indices.add(index)

        if semester:

            roman = ROMAN_NUMERALS[semester]
            heading_pattern = rf"\bsemester\s+{roman}\b"

            if re.search(heading_pattern, text, re.IGNORECASE):

                next_index = index + 1

                if next_index < len(chunks):

                    next_chunk = chunks[next_index]

                    if (
                        next_chunk.get("document") == document
                        and next_chunk["page"] == page
                    ):
                        text += "\n" + next_chunk["text"]
                        used_indices.add(next_index)

        results.append({
            "document": document,
            "page": page,
            "text": text,
            "score": float(final_scores[index])
        })

        if len(results) >= top_k:
            break

    return results


if __name__ == "__main__":

    question = input("\nEnter a question: ")

    results = retrieve(question)

    print("\nRetrieved passages:")

    for result in results:

        print("\nDocument:", result["document"])
        print("Page:", result["page"])
        print("Score:", round(result["score"], 4))
        print("Text:", result["text"][:1000])
