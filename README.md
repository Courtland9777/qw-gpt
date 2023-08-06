# HollyGPT: A Robust PDF Document Processor and Search Engine

HollyGPT is a powerful tool designed for processing large sets of PDF documents and enabling efficient, context-based search through their content. It utilizes language embeddings to represent document content in a vector space, making it easy to find similar content based on user-provided prompts.

## Features

- **PDF Document Processing**: Processes PDF files, splitting the content into chunks and embedding these chunks into a vector space using a pre-trained language model.
- **Search Engine**: Conducts similarity searches within the embedded vector space using user-provided prompts. It can also provide similarity measures in the search results.

## Requirements

This project relies on the 'langchain' Python package (version 0.0.249). Please refer to the `requirements.txt` file for details.

## Setup

Clone the repository to your local machine:

```bash
git clone https://github.com/courtland9777/holly-gpt.git
```

Navigate into the cloned repository:

```bash
cd holly-gpt
```

Install the necessary Python packages:

```bash
pip install -r requirements.txt
```

## Usage

To process PDF documents, run the `ingest.py` script. The script will process all PDFs in the source_documents directory and store the generated embeddings for future use.

```bash
python ingest.py
```

To conduct a similarity search, run the `HollyGPT.py` script. You can provide a prompt and decide whether to show similarity measures using the `--prompt` and `--show_similarity` flags, respectively:

```bash
python HollyGPT.py --prompt "<Your Prompt Here>" --show_similarity
```

If the `--prompt` flag is not provided, the script will prompt you to enter a prompt. If the `--show_similarity` flag is not provided, the script will not show similarity measures in the search results.

## License

All Rights Reserved
