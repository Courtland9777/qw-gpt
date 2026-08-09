# QwGPT

[![CI](https://github.com/Courtland9777/qw-gpt/actions/workflows/ci.yml/badge.svg)](https://github.com/Courtland9777/qw-gpt/actions/workflows/ci.yml)

QwGPT is an independent local prototype for PDF/document processing and retrieval workflows. It uses a Streamlit web UI, `pypdf` PDF text extraction, source/page metadata, result formatting, and Chroma-backed retrieval.

This repository is presented as a selected technical project, not as production software or a reusable healthcare product. It is not HIPAA validated, has not been clinically validated, is not deployment-ready, and should not be used with patient data, protected health information, credentials, private business documents, or other sensitive documents.

## Project Status

- Independent local prototype for portfolio review and interview discussion.
- Demonstrates a document ingestion and retrieval workflow using a local Streamlit plus Chroma run path.
- Does not claim production readiness, clinical use, patient-data handling, model training, ML research, or public healthcare software status.
- No standard open-source license is included; treat this repository as all rights reserved unless a future license decision changes that.

## Current Functionality

- Upload one or more PDF files through the Streamlit UI.
- Extract page text from uploaded PDFs with `pypdf`.
- Store extracted page text and source/page metadata in a Chroma collection.
- Query the Chroma collection from the UI and display matching retrieved text.
- Optionally show Chroma distance values for returned results.
- List stored source file names and remove all entries for a selected file.

## Project Structure

- `src/qw_gpt_web_ui.py`: Streamlit application entry point.
- `src/user_interaction_handlers.py`: PDF ingestion, Chroma query formatting, file listing, and delete handlers.
- `src/loaders.py`: Chroma HTTP client and collection setup.
- `docker-compose.yml`: Local Streamlit plus Chroma runtime.
- `Dockerfile`: Streamlit application container image.
- `app/src/source_documents/ICD-10-CM-Guidelines-April 1, FY2023.pdf`: Tracked public guideline PDF used as repository evidence; do not commit private, sensitive, or patient-specific documents.

## Run With Docker Compose

The supported local run path is Docker Compose:

```bash
docker compose up --build
```

Then open the Streamlit UI at:

```text
http://localhost:8505
```

The Compose file starts:

- `qw-gpt`: Streamlit app on host port `8505`.
- `chroma`: Chroma service on host port `8000`.
- `index_data`: Docker volume for Chroma index data.

The app reads these environment variables:

- `CHROMA_HOST`: Chroma host name. Defaults to `chroma`, which matches the Compose service name.
- `CHROMA_PORT`: Chroma port. Defaults to `8000`.

For normal Compose usage, no extra environment variables are required.

## Local Python Run

Direct local Python execution is possible only when a Chroma service is already reachable and dependencies are installed:

```bash
pip install -r requirements.txt
CHROMA_HOST=localhost CHROMA_PORT=8000 streamlit run src/qw_gpt_web_ui.py --server.port=8505
```

Use Docker Compose unless you intentionally want to manage Chroma separately. Do not create local `.env` files, generated data, logs, downloaded PDFs, Chroma indexes, or runtime artifacts for normal validation.

## Local Validation

Run the lightweight local validation path before opening a pull request:

```bash
bash validate.sh
```

This compiles the Python source, runs the unit tests, validates the Docker Compose configuration, and checks the diff for whitespace errors. It does not start Streamlit or Chroma.

## License

No standard open-source license file is included. Unless and until a license is added, this project should be treated as all rights reserved.
