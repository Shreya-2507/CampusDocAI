import pymupdf

PDF_PATH = "documents/university_curriculum.pdf"

document = pymupdf.open(PDF_PATH)

print("Total PDF pages:", len(document))

for page_number, page in enumerate(document, start=1):
    text = page.get_text()

    if text.strip():
        print(f"\n--- Page {page_number} ---")
        print(text[:500])

document.close()
