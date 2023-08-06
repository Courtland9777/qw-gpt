import concurrent.futures
import logging
import multiprocessing
import os
from pathlib import Path

from langchain.document_loaders import PyPDFLoader
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma

from pdf_utils import add_processed_file_obj, has_pdf_file_objs, load_processed_file_objs

logging.basicConfig(level=logging.INFO)

processed_file_objs_path: Path = Path(os.getenv('PROCESSED_FILES_PATH', './processed_file_objs.txt'))

# Check for the existence of processed_file_objs.txt or create it if it doesn't exist
if not processed_file_objs_path.exists():
    with processed_file_objs_path.open('w') as file_obj:
        pass


def process_file_obj(file_obj_path: Path, embeddings: HuggingFaceEmbeddings,
                     text_splitter: RecursiveCharacterTextSplitter,
                     collection_name: str, persist_directory: str) -> None:
    """
    Processes a single file_obj, creating embeddings and
    adding the file_obj to the processed list.

    Args:
        file_obj_path (Path): The path to the file_obj to process.
        embeddings (HuggingFaceEmbeddings): The embeddings model to use.
        text_splitter (RecursiveCharacterTextSplitter): The text splitter to use.
        collection_name (str): The name of the collection to add the file_obj to.
        persist_directory (str): The directory to persist the collection to.
    """
    loader = PyPDFLoader(str(file_obj_path))
    documents = loader.load_and_split(text_splitter)
    Chroma.from_documents(documents, embedding=embeddings,
                          collection_name=collection_name,
                          persist_directory=persist_directory)
    add_processed_file_obj(processed_file_objs_path, file_obj_path.name)
    logging.info(f"Processed file_obj {file_obj_path.name}")


def process_file_obj_wrapper(file_obj_path: Path, embeddings: HuggingFaceEmbeddings,
                             text_splitter: RecursiveCharacterTextSplitter,
                             collection_name: str, persist_directory: str) -> None:
    """
    Wrapper function that processes a single file_obj, creating embeddings and adding the file_obj to the processed list.

    Args:
        file_obj_path (Path): The path to the file_obj to process.
        embeddings (HuggingFaceEmbeddings): The embeddings model to use.
        text_splitter (RecursiveCharacterTextSplitter): The text splitter to use.
        collection_name (str): The name of the collection to add the file_obj to.
        persist_directory (str): The directory to persist the collection to.
    """
    try:
        process_file_obj(file_obj_path, embeddings, text_splitter, collection_name, persist_directory)
    except Exception as e:
        logging.error(f"An error occurred while processing file_obj {file_obj_path.name}: {str(e)}")


def main() -> None:
    """
    Main function that controls the flow of the program. 
    It loads the necessary resources,
    checks for new file_objs to process, and processes any it finds.
    """
    source_documents = Path(os.environ.get('SOURCE_DOCUMENTS', './source_documents'))
    if not has_pdf_file_objs(source_documents):
        logging.warning("No PDF file_obj found in source_documents")
        return

    chunk_size = int(os.environ.get('CHUNK_SIZE', '500'))
    chunk_overlap = int(os.environ.get('CHUNK_OVERLAP', '50'))
    model_name = os.environ.get('MODEL_NAME', 'all-MiniLM-L6-v2')
    persist_directory = os.environ.get('PERSIST_DIRECTORY', 'db')
    collection_name = os.environ.get('COLLECTION_NAME', 'index')
    num_processes = int(os.environ.get('NUM_PROCESSES', multiprocessing.cpu_count()))

    embeddings = HuggingFaceEmbeddings(model_name=model_name)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    processed_file_obj_names = load_processed_file_objs(processed_file_objs_path)

    unprocessed_file_objs = [file_obj_path for file_obj_path in source_documents.glob('*.pdf') if
                             file_obj_path.name not in processed_file_obj_names]

    if not unprocessed_file_objs:
        logging.info("No new file_objs to ingest in source_documents.")
        return

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_processes) as executor:
        futures = [executor.submit(process_file_obj_wrapper, file_obj_path, embeddings, text_splitter,
                                   collection_name, persist_directory) for file_obj_path in unprocessed_file_objs]
        for future in concurrent.futures.as_completed(futures):
            try:
                future.result()
            except Exception as e:
                logging.error(f'An error occurred while processing file_obj {future.result().name}: {str(e)}')


if __name__ == "__main__":
    main()
