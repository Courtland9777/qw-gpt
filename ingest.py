import multiprocessing
from functools import partial
import logging
import os
from pathlib import Path

from langchain.document_loaders import PyPDFLoader
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma

from pdf_utils import add_processed_file, has_pdf_files, load_processed_files

logging.basicConfig(level=logging.INFO)

processed_files_path: Path = Path(os.getenv('PROCESSED_FILES_PATH', './processed_files.txt'))


def process_file(file_path: Path, embeddings: HuggingFaceEmbeddings,
                 text_splitter: RecursiveCharacterTextSplitter,
                 collection_name: str, persist_directory: str) -> None:
    """
    Processes a single file, creating embeddings and
    adding the file to the processed list.

    Args:
        file_path (Path): The path to the file to process.
        embeddings (HuggingFaceEmbeddings): The embeddings model to use.
        text_splitter (RecursiveCharacterTextSplitter): The text splitter to use.
        collection_name (str): The name of the collection to add the file to.
        persist_directory (str): The directory to persist the collection to.
    """
    loader = PyPDFLoader(str(file_path))
    docs = loader.load_and_split(text_splitter)
    Chroma.from_documents(docs, embedding=embeddings,
                          collection_name=collection_name,
                          persist_directory=persist_directory)
    add_processed_file(processed_files_path, file_path.name)
    logging.info(f"Processed file {file_path.name}")


def process_file_wrapper(file_path, embeddings, text_splitter, collection_name, persist_directory):
    try:
        process_file(file_path, embeddings, text_splitter, collection_name, persist_directory)
    except Exception as e:
        logging.error(f"An error occurred while processing file {file_path.name}: {str(e)}")


def main() -> None:
    """
    Main function that controls the flow of the program. 
    It loads the necessary resources,
    checks for new files to process, and processes any it finds.
    """
    source_documents = Path(os.getenv('SOURCE_DOCUMENTS', './source_documents'))
    if not has_pdf_files(source_documents):
        logging.error("No PDF file found in source_documents")
        return

    chunk_size = int(os.getenv('CHUNK_SIZE', '500'))
    chunk_overlap = int(os.getenv('CHUNK_OVERLAP', '50'))
    model_name = os.getenv('MODEL_NAME', 'all-MiniLM-L6-v2')
    persist_directory = os.getenv('PERSIST_DIRECTORY', 'db')
    collection_name = os.getenv('COLLECTION_NAME', 'index')

    embeddings = HuggingFaceEmbeddings(model_name=model_name)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    # A collection of file names that have already been run from a txt file
    processed_files = load_processed_files(processed_files_path)

    unprocessed_files = [file_path for file_path in source_documents.glob('*.pdf') if
                         file_path.name not in processed_files]

    if not unprocessed_files:
        logging.info("No new files to ingest in source_documents.")
        return

    with multiprocessing.Pool() as pool:
        pool.map(partial(process_file_wrapper, embeddings=embeddings, text_splitter=text_splitter,
                         collection_name=collection_name, persist_directory=persist_directory), unprocessed_files)


if __name__ == "__main__":
    main()
