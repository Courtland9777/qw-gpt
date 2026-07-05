# Query Writer GPT Web UI

Query Writer GPT is an independent local prototype and technical project for exploring PDF/document ingestion and retrieval workflows. It uses a Streamlit web UI with Chroma as the backing vector database.

This is not production healthcare software, is not HIPAA validated, and has not been clinically validated. Do not use it with patient data, protected health information, credentials, private business documents, or other sensitive documents.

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
- `app/src/source_documents/ICD-10-CM-Guidelines-April 1, FY2023.pdf`: Only tracked source-document file currently in this repository; do not commit private or sensitive documents.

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

Direct local Python execution is possible only when a Chroma service is reachable and dependencies are installed:

```bash
pip install -r requirements.txt
CHROMA_HOST=localhost CHROMA_PORT=8000 streamlit run src/qw_gpt_web_ui.py --server.port=8505
```

Use Docker Compose unless you intentionally want to manage Chroma separately.

## Local Validation

Run the lightweight local validation path before opening a pull request:

```bash
bash validate.sh
```

This compiles the Python source, runs the unit tests, and validates the Docker Compose configuration. It does not start Streamlit or Chroma.

## License

No standard open-source license file is included. Unless and until a license is added, this project should be treated as all rights reserved.
