import pymupdf

PDF_PATH = "documents/university_curriculum.pdf"

document = pymupdf.open(PDF_PATH)

# Inspect PDF pages 29 to 32
for page_number in range(29, 33):

    page = document[page_number - 1]

    print(f"\n{'='*60}")
    print(f"PDF PAGE {page_number}")
    print(f"{'='*60}")

    print(page.get_text())

document.close()
