import csv
import time
import resource
import traceback
from qa import ask_question

INPUT_FILE = "evaluation_questions.csv"
OUTPUT_FILE = "after_results_updated.csv"

results = []

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    questions = list(csv.DictReader(file))

print("\n====================================")
print("   CAMPUSDOC AI - IMPROVED EVALUATION")
print("====================================")
print("Total questions:", len(questions))

for index, item in enumerate(questions, start=1):
    question_id = item["Question_ID"]
    question = item["Question"]

    print(f"\n[{index}/{len(questions)}] {question_id}: {question}")

    start_time = time.perf_counter()

    try:
        answer = ask_question(question)
        status = "Success"
    except Exception as error:
        answer = f"ERROR: {error}"
        status = "Failed"
        traceback.print_exc()

    response_time = time.perf_counter() - start_time

    print("Response time:", round(response_time, 2), "seconds")
    print("Answer:", answer[:500])

    results.append({
        "Question_ID": question_id,
        "Category": item["Category"],
        "Question": question,
        "Expected_Answer": item["Expected_Answer"],
        "Source_PDF_Page": item["Source_PDF_Page"],
        "Actual_Answer": answer,
        "Response_Time_Seconds": round(response_time, 2),
        "Status": status,
        "Correctness_Score": "",
        "Hallucination_Flag": "",
        "Evaluation_Notes": ""
    })

if results:
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    peak_memory_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    average_time = sum(
        row["Response_Time_Seconds"] for row in results
    ) / len(results)

    print("\n====================================")
    print("          EVALUATION SUMMARY")
    print("====================================")
    print("Questions processed:", len(results))
    print("Average response time:", round(average_time, 2), "seconds")
    print("Python peak memory:", round(peak_memory_mb, 2), "MB")
    print("Results saved to:", OUTPUT_FILE)
    print("====================================")
