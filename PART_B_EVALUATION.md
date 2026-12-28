# Part B: CampusDoc AI Evaluation

## 1. Evaluation Objective

The objective was to measure the accuracy, response time, memory usage and reliability of CampusDoc AI when answering questions using the AICTE Model Curriculum for Artificial Intelligence and Data Science.

## 2. Test Dataset

A total of 25 questions were prepared:

- 10 Easy questions
- 10 Hard questions
- 5 Unanswerable questions

The unanswerable questions tested whether the assistant could recognise information that was absent from the provided document and refuse to invent an answer.

## 3. Evaluation Method

Each question was submitted to CampusDoc AI.

The evaluation script recorded:
- Generated answer
- Response time
- Python peak memory usage
- Question category
- Expected answer
- Source PDF page
- Correctness score
- Hallucination assessment

Answers were manually assessed using three scores:

- 1.0: Fully correct
- 0.5: Partially correct
- 0.0: Incorrect

Correct refusals for unanswerable questions received a score of 1.0.

## 4. Baseline and Updated Performance

| Metric | Baseline | Updated |
|---|---:|---:|
| Questions tested | 25 | 25 |
| Average response time | 21.26 sec | 20.26 sec |
| Peak Python memory | 1155.18 MB | 1156.69 MB |
| Correct unanswerable refusals | 5/5 | 5/5 |

The updated version reduced average response time by approximately 4.7%.

Memory usage remained almost unchanged, increasing by approximately 1.5 MB.

The updated evaluation achieved a weighted score of 84%.

## 5. Accuracy Assessment

| Result | Number |
|---|---:|
| Fully correct outcomes, including correct refusals | 19 |
| Partially correct answers | 4 |
| Incorrect answers | 2 |
| Total | 25 |

Strict accuracy on answerable questions:

14 fully correct answers out of 20 answerable questions = 70%.

Unanswerable question handling:

5 out of 5 correctly refused = 100%.

Weighted score:

(19 + 4 × 0.5) / 25 × 100 = 84%.

## 6. Three Major Failure Cases

### Failure 1: H03 - False Refusal

The assistant refused to answer a Mathematics III question even though the relevant passage was retrieved from PDF page 77.

Possible improvement:
Improve context filtering and ensure the model uses relevant retrieved passages before refusing.

### Failure 2: H07 - Incomplete Answer

The assistant identified ensemble methods and deep learning but missed several other machine-learning methods listed in the curriculum.

Possible improvement:
Retrieve the complete relevant section and improve query expansion and answer extraction.

### Failure 3: H10 - Wrong Topic

The assistant returned IoT application examples such as smart parking and smart irrigation instead of the expected software-development topics.

Possible improvement:
Improve topic-specific retrieval and keyword matching to distinguish application examples from software-development concepts.

Additional issue:
H02 included specific examples such as factorial and Fibonacci. These require verification against the cited source passages before being classified as hallucinations.

## 7. Hallucination Assessment

The five unanswerable questions were correctly refused.

Two answers, H02 and H07, contain additional details that require verification against their source passages.

H03 was a false refusal, while H10 was a wrong-topic answer. Neither is automatically classified as a hallucination.

The hallucination assessment is therefore provisional rather than a definitive numerical hallucination rate.

## 8. Limitations

1. The evaluation uses only one curriculum document.
2. Correctness was assessed manually.
3. Some complex questions received incomplete answers.
4. The updated version included multiple retrieval and prompt improvements. Therefore, the comparison does not isolate the effect of one individual change.
5. Response times and memory usage may vary depending on system load.

## 9. Future Improvements

- Improve retrieval precision for complex questions.
- Add section-aware context selection.
- Reduce unsupported details in generated answers.
- Improve answer completeness.
- Expand evaluation to additional documents in future versions.

## 10. Conclusion

CampusDoc AI successfully demonstrated local document-based question answering using an open-source language model.

It achieved an 84% weighted evaluation score and correctly refused all five unanswerable questions.

The evaluation also identified areas requiring improvement, particularly retrieval precision, answer completeness and grounded generation.

The project demonstrates the potential of on-device AI for answering questions about university documents while keeping document processing local.
