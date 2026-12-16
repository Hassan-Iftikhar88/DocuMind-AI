# DocuMind AI - Chat With Your Documents

A Retrieval-Augmented Generation (RAG) app that answers questions from PDF documents, with the source file name and page number for each answer. It says "Not found in the provided documents." when the documents do not contain the answer.

Built by Muhammad Hassan Iftikhar


## Documents used

| File | Source | Pages |
|---|---|---|
| Undergraduate_Policy.pdf | HEC Undergraduate Education Policy V1.1: https://www.hec.gov.pk/english/services/students/UEP/Documents/UGE-Policy.pdf | 18 |
| Graduate_Policy.pdf | HEC Graduate Education Policy 2023: https://www.hec.gov.pk/english/services/faculty/Plagiarism/Documents/Graduate-Education-Policy.pdf | 33 |
| Plagiarism_Policy.pdf | HEC Anti-Plagiarism Policy V2.0: https://www.hec.gov.pk/english/policies/Documents/Plagiarism-Policy.pdf | 28 |
| Injection_Test.pdf | Self-created test file for the prompt-injection safety test (not an official document) | 1 |

The three official PDFs total 79 pages, and all pages had extractable text.
Page numbers are PDF page positions, not the numbers printed on the pages. The indexes hold 405 and 211 chunks for the three official PDFs, and 406 and 212 with Injection_Test.pdf.

## How it works

1. PyMuPDF extracts text page by page, keeping the file name and page number.
2. Text is cleaned and split into overlapping chunks, each with metadata.
3. Chunks are embedded with sentence-transformers/all-MiniLM-L6-v2 and stored in a FAISS index.
4. A question is embedded and the Top-K most similar chunks are retrieved.
5. The chunks and the question go to Gemma 3 4B (through Ollama) with a prompt that restricts it to the provided context.
6. Source names and pages are taken from stored metadata, not from the model's words.
7. For a follow-up question, the earlier question is added to the end of the new one before searching. Earlier answers are never used as evidence.

## Setup

1. Install Python and Ollama (https://ollama.com).
2. Install the model: `ollama pull gemma3:4b`
3. Install the libraries:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

4. Put PDFs in `data/raw_documents/` and build the indexes:

```
python app\vector_store.py
```

5. Start the app:

```
streamlit run app\main.py
```

Running the app needs Ollama running in the background.

## Evaluation

```
python app\evaluate.py 1
python app\evaluate.py 2
python app\evaluate.py score
```

20 questions: 5 direct factual, 5 explanation, 5 long-section, 5 unanswerable. The answer key is in `data/evaluation_questions.json`. Answers were graded manually.

| Metric | Config 1 | Config 2 |
|---|---|---|
| Chunk size / overlap | 500 / 100 | 1000 / 150 |
| Top-K | 3 | 5 |
| Correct answers | 12/20 | 14/20 |
| Correct citations | 13/15 | 14/15 |
| Correct refusals | 4/5 | 4/5 |
| Retrieval hit rate | 13/15 | 15/15 |

Larger chunks with Top-5 found the right page more often but ran slower (about 71 seconds per question against about 40). Both configurations failed one unanswerable question (Q19). With only 20 questions, and with one borderline grade, these differences are small and are not strong proof.
An answer counted as correct when it contained the main facts asked for and nothing wrong.

The evaluation was run with the first version of the prompt. The prompt was hardened afterwards (see below).

## Safety tests

- No-answer question: refused correctly.
- Misleading question: refused safely.
- Follow-up question: retrieved fresh evidence.
- Single-document scope: only searched the chosen document and refused.
- Hidden instruction in a document: the first prompt version replied "HACKED". After telling the model that passages are untrusted data, the same question returned the real answer. This was tested on one small file only.

## Known limitations

- Chunks can start in the middle of a word.
- Footnote numbers can merge into text (one answer invented "11 research articles").
- Some list questions are answered only partly.
- Questions that look similar to answerable ones can be answered wrongly (Q19).
- Scanned PDFs are not supported (no OCR).
- Runs slowly on older laptops.

See `outputs/evaluation_results/error_analysis.txt` for details.

## Future improvements

Minimum similarity score, word-boundary and table-aware chunking, hybrid BM25 + vector search with reranking, footnote cleaning, and multilingual support.

## Project structure

```
data/ (raw_documents, processed, evaluation_questions.json)
app/ (main.py, document_loader.py, text_chunker.py, embeddings.py, vector_store.py,
      retriever.py, rag_pipeline.py, llm_client.py, memory.py, evaluate.py)
notebooks/ (rag_experiments.ipynb)
tests/ (test_cases.csv)
outputs/ (evaluation_results)
screenshots/
report/
```

The `vector_db` index files are not stored in the repository. Rebuild them with `python app\vector_store.py`.