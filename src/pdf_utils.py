# pdf_utils.py
import logging
from pathlib import Path


def has_pdf_files(directory_path: Path) -> bool:
    """Checks if the directory contains any PDF files."""
    try:
        logging.info("Checking for PDF files...")
        files = directory_path.rglob('*.pdf')
        return any(files)
    except Exception as e:
        logging.error(f"An error occurred while checking for PDF files in directory {directory_path}: {str(e)}")
        return False


def load_or_create_processed_filenames_set(file_name: Path) -> set:
    """loads a set of processed filenames from a specified text file."""
    logging.info("Loading processed files...")
    try:
        if not file_name.is_file():
            logging.warning(f"{file_name} does not exist. Creating it now.")
            file_name.touch()
            return set()
        with file_name.open('r') as file:
            return set(line.strip() for line in file)
    except Exception as e:
        logging.error(f"An error occurred while loading processed files from {file_name}: {str(e)}")
        return set()


def append_processed_filename_to_text_file(file_path: Path, file_name: str):
    """Appends a processed file name to a text file."""
    if file_path.exists() and file_path.is_file() and file_name:
        try:
            with file_path.open('a') as file:
                file.write(file_name + '\n')
            logging.info(f"File {file_name} processed and added to the list.")
        except Exception as e:
            logging.error(f"An error occurred while adding {file_name} to {file_path}: {str(e)}")
    else:
        logging.error(f"Invalid file_path or file_name provided.")
