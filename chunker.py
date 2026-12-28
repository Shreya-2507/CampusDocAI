import pymupdf
import json
from pathlib import Path

DOCUMENTS_FOLDER = Path("documents")

CHUNK_SIZE = 100
OVERLAP = 25


def create_chunks(text, page_number, document_name):

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):

        end = start + CHUNK_SIZE
        chunk_text = " ".join(words[start:end])

        if chunk_text.strip():
            chunks.append({
                "document": document_name,
                "page": page_number,
                "text": chunk_text
            })

        start += CHUNK_SIZE - OVERLAP

    return chunks


# Find all PDF files
pdf_files = sorted(DOCUMENTS_FOLDER.glob("*.pdf"))

if not pdf_files:
    raise FileNotFoundError(
        "No PDF files found inside the documents folder."
    )

all_chunks = []

# Process every PDF
for pdf_path in pdf_files:

    print(f"\nProcessing: {pdf_path.name}")

    document = pymupdf.open(pdf_path)

    document_chunks = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text()

        if text.strip():
            page_chunks = create_chunks(
                text,
                page_number,
                pdf_path.name
            )

            document_chunks.extend(page_chunks)

    document.close()

    all_chunks.extend(document_chunks)

    print("Chunks created:", len(document_chunks))


print("\n================================")
print("DOCUMENT PROCESSING COMPLETED")
print("================================")
print("PDF files processed:", len(pdf_files))
print("Total chunks created:", len(all_chunks))


# Save all document chunks
with open("chunks.json", "w", encoding="utf-8") as file:

    json.dump(
        all_chunks,
        file,
        ensure_ascii=False,
        indent=4
    )

print("Saved successfully to chunks.json")
