import requests
import time
import re
import pymupdf

from retriever import retrieve, detect_semester

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen3:1.7b"

PDF_PATH = "documents/university_curriculum.pdf"

ROMAN_NUMERALS = [
    "", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"
]


def normalize_header(value):
    return re.sub(r"\s+", " ", str(value or "")).strip().lower()


def find_semester_headings(page):
    """
    Find semester headings and their vertical positions.
    """

    words = page.get_text("words")
    headings = []

    for i, word in enumerate(words):

        current_word = word[4].strip().upper()

        if current_word != "SEMESTER":
            continue

        if i + 1 >= len(words):
            continue

        next_word = words[i + 1]

        # Ensure the two words belong to the same text line.
        if word[5] != next_word[5] or word[6] != next_word[6]:
            continue

        roman = next_word[4].strip().upper()

        if roman in ROMAN_NUMERALS[1:]:

            headings.append({
                "roman": roman,
                "y": word[1]
            })

    return headings


def extract_semester_from_pdf(semester):

    roman = ROMAN_NUMERALS[semester]

    pdf = pymupdf.open(PDF_PATH)

    for page_number, page in enumerate(pdf, start=1):

        headings = find_semester_headings(page)

        target_heading = next(
            (
                heading for heading in headings
                if heading["roman"] == roman
            ),
            None
        )

        if not target_heading:
            continue

        heading_y = target_heading["y"]

        # Find the next semester heading below the target heading.
        next_heading_y = min(
            (
                heading["y"] for heading in headings
                if heading["y"] > heading_y
            ),
            default=float("inf")
        )

        tables = page.find_tables()

        # Select the table located between this heading
        # and the next semester heading.
        matching_tables = [
            table for table in tables.tables
            if table.bbox[1] > heading_y
            and table.bbox[1] < next_heading_y
        ]

        if not matching_tables:
            continue

        # Select the table closest below the heading.
        selected_table = min(
            matching_tables,
            key=lambda table: table.bbox[1]
        )

        rows = selected_table.extract()

        if not rows or len(rows) < 2:
            continue

        headers = [
            normalize_header(header)
            for header in rows[0]
        ]

        if "course code" not in headers:
            continue

        if "course title" not in headers:
            continue

        code_index = headers.index("course code")
        title_index = headers.index("course title")

        credit_index = next(
            (
                i for i, header in enumerate(headers)
                if header in ("c", "credit", "credits")
            ),
            None
        )

        if credit_index is None:
            continue

        weekly_index = next(
            (
                i for i, header in enumerate(headers)
                if "weekly" in header
            ),
            None
        )

        lecture_index = next(
            (i for i, header in enumerate(headers) if header == "l"),
            None
        )

        tutorial_index = next(
            (i for i, header in enumerate(headers) if header == "t"),
            None
        )

        practical_index = next(
            (i for i, header in enumerate(headers) if header == "p"),
            None
        )

        courses = []

        for row in rows[1:]:

            if not row or len(row) <= max(code_index, title_index):
                continue

            code = str(row[code_index] or "").strip()
            title = str(row[title_index] or "").strip()

            if not code or code.lower() in ("none", "total"):
                continue

            if not title:
                continue

            def value_at(index):

                if index is None or index >= len(row):
                    return "-"

                return str(row[index] or "-").replace(
                    "\n", " "
                ).strip()

            courses.append({
                "code": code,
                "title": re.sub(r"\s+", " ", title),
                "weekly": value_at(weekly_index),
                "lecture": value_at(lecture_index),
                "tutorial": value_at(tutorial_index),
                "practical": value_at(practical_index),
                "credits": value_at(credit_index)
            })

        if courses:

            pdf.close()

            print(
                f"Matched Semester {roman} heading "
                f"with the table below it on page {page_number}."
            )

            return courses, page_number

    pdf.close()

    return [], None


def ask_question(question):

    total_start = time.perf_counter()

    semester = detect_semester(question)

    # Use structured PDF table extraction for semester questions.
    if semester:

        extraction_start = time.perf_counter()

        courses, source_page = extract_semester_from_pdf(semester)

        extraction_time = time.perf_counter() - extraction_start

        if courses:

            answer = (
                f"Semester {ROMAN_NUMERALS[semester]} includes "
                f"the following courses:\n\n"
            )

            for number, course in enumerate(courses, start=1):

                answer += (
                    f"{number}. **{course['code']} "
                    f"{course['title']}**\n"
                )

                if course["weekly"] != "-":
                    answer += (
                        f"   - Weekly hours: {course['weekly']}\n"
                    )

                answer += (
                    f"   - Lecture hours: {course['lecture']}\n"
                    f"   - Tutorial hours: {course['tutorial']}\n"
                    f"   - Practical hours: {course['practical']}\n"
                    f"   - Credits: {course['credits']}\n\n"
                )

            answer += (
                f"Source: {PDF_PATH}, PDF page {source_page}."
            )

            total_time = time.perf_counter() - total_start

            print("\n---------- PERFORMANCE ----------")
            print(f"Table extraction time: {extraction_time:.2f} seconds")
            print("Generation time: 0.00 seconds (structured extraction)")
            print(f"Total time: {total_time:.2f} seconds")
            print("---------------------------------\n")

            return answer

        return (
            f"I could not extract the Semester "
            f"{ROMAN_NUMERALS[semester]} table from the document."
        )

    # Use retrieval and the local LLM for other questions.
    retrieval_start = time.perf_counter()

    results = retrieve(question, top_k=5)

    retrieval_time = time.perf_counter() - retrieval_start

    context = ""

    for result in results[:3]:

        context += (
            f"\n[Document: {result['document']}, "
            f"PDF Page: {result['page']}]\n"
        )

        context += result["text"] + "\n"

    prompt = f"""
You are CampusDoc AI. Answer questions using the provided
university curriculum passages.

RULES:
1. Answer directly using relevant information in the context.
2. If a passage clearly contains the requested information,
   use it even if it also contains unrelated information.
3. Ignore unrelated information in retrieved passages.
4. Never invent facts or add unsupported information.
5. If the requested information is genuinely absent from all
   provided passages, respond exactly:
   "I could not find this information in the provided document."
6. Cite the document name and PDF page number of the passage used.
7. Keep the answer concise.

Context:
{context}

Question:
{question}

Answer:
"""

    generation_start = time.perf_counter()

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    generation_time = time.perf_counter() - generation_start
    total_time = time.perf_counter() - total_start

    print("\n---------- PERFORMANCE ----------")
    print(f"Retrieval time: {retrieval_time:.2f} seconds")
    print(f"Generation time: {generation_time:.2f} seconds")
    print(f"Total time: {total_time:.2f} seconds")
    print("---------------------------------\n")

    return response.json()["response"]


if __name__ == "__main__":

    print("\n================================")
    print("          CAMPUSDOC AI")
    print("================================")
    print("Ask questions about your curriculum documents.")
    print("Type 'exit' to close the assistant.")

    while True:

        question = input("\nAsk your question: ").strip()

        if question.lower() == "exit":
            print("\nCampusDoc AI: Goodbye!")
            break

        if not question:
            continue

        print("\nThinking...")

        try:
            answer = ask_question(question)

            print("\nCampusDoc AI Answer:\n")
            print(answer)

        except requests.RequestException as error:
            print("\nCould not connect to Ollama:", error)

        except Exception as error:
            print("\nAn error occurred:", error)
