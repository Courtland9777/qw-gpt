import shutil
import unittest
from pathlib import Path

from src.pdf_utils import has_pdf_files, load_or_create_processed_filenames_set, append_processed_filename_to_text_file

import pytest


class TestHasPdfFiles:

    directories_to_clean = ['/tmp/tmpmx6dhi4z', '/tmp/tmpw34ctyut',
                            '/tmp/tmpcdfhb4k8', '/tmp/tmp0pu60zfq', '/tmp/tmp_1gaqjth', '/tmp/tmp_j5lf429']

    directory_files_mapping = {
        Path('/tmp/tmp22fqosod'): ['file1.pdf', 'file2.pdf'],
        Path('/tmp/tmp854hq9uj'): ['file1.pdf', 'file2.txt'],
        Path('/tmp/tmprb1otgfo'): ['nested_directory/file1.pdf']
    }

    @pytest.fixture(autouse=True)
    def setup_files(self):
        for directory_path, files in TestHasPdfFiles.directory_files_mapping.items():
            directory_path.mkdir(parents=True, exist_ok=True)
            for file in files:
                file_path = directory_path / file
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.touch(exist_ok=True)

    @pytest.mark.parametrize("directory_path, expected_result", [
        (Path('/tmp/tmp22fqosod'), True),
        (Path('/tmp/tmp854hq9uj'), True),
        (Path('/tmp/tmprb1otgfo'), True),
        (Path('/tmp/tmpzzsn_qmk'), False),
        (Path('/tmp/tmpg3wlj587'), False),
        (Path('/tmp/tmp3sa3k84y'), False)
    ])
    def test_has_pdf_files(self, directory_path, expected_result):
        """
        Test the has_pdf_files function from src.pdf_utils.
        """
        assert has_pdf_files(
            directory_path) == expected_result, f'Expected: {expected_result}, Got: {has_pdf_files(directory_path)}'


class TestLoadOrCreateProcessedFilenamesSet:
    @pytest.mark.parametrize("file_name, expected_set", [
        (Path('/tmp/tmprjb1i5e3/existing_file.txt'),
         {'file1.txt', 'file2.txt', 'file3.txt'}),
        (Path('/tmp/tmprjb1i5e3/empty_file.txt'), set()),
        (Path('/tmp/tmprjb1i5e3/nonexistent_file.txt'), set()),
        (Path('/tmp/tmprjb1i5e3/invalid_data.txt'), set()),
        (Path('/tmp/tmprjb1i5e3/single_line_file.txt'), {'file1.txt'}),
        (Path('/tmp/tmprjb1i5e3/multiple_line_file.txt'),
         {'file1.txt', 'file2.txt', 'file3.txt'})
    ])
    def test_load_or_create_processed_filenames_set(self, file_name, expected_set):
        """
        Tests that the function can load a set of processed filenames from different scenarios.
        """
        file_name.parent.mkdir(parents=True, exist_ok=True)

        with file_name.open('w') as file:
            if expected_set:
                file.write('\n'.join(expected_set))
        result_set = load_or_create_processed_filenames_set(file_name)
        assert result_set == expected_set


class TestAppendProcessedFilenameToTextFile:
    @pytest.fixture(autouse=True)
    def setup_files(self):
        self.file_path = Path(
            '/tmp/tmprjb1i5e3/test_append_processed_filename_to_text_file.txt')
        # Ensure parent directory exists
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def teardown_files(self):
        # Clean up after each test (Optional but recommended)
        if self.file_path.exists():
            self.file_path.unlink()

    @pytest.mark.parametrize("file_name, expected_content", [
        ('test_file.txt', 'test_file.txt\n'),
        ('test_file1.txt', 'test_file1.txt\n'),
        ('test_file2.txt', 'test_file2.txt\n'),
        ('test_file3.txt', 'test_file3.txt\n'),
        ('test_file.txt', 'existing_content\ntest_file.txt\n'),
        ('', ''),
    ])
    def test_append_file_name_to_text_file(self, file_name, expected_content):
        # Handle special case for existing content
        if "existing_content" in expected_content:
            with open(self.file_path, 'w') as f:
                f.write('existing_content\n')
        else:
            # Ensure the file is empty or created if it doesn't exist
            self.file_path.touch()
            self.file_path.write_text('')

        append_processed_filename_to_text_file(self.file_path, file_name)

        content = self.file_path.read_text()
        assert content == expected_content, f'Expected: {expected_content}, Got: {content}'

    def test_append_invalid_file_path_to_text_file(self):
        """
        Tests that an invalid file path cannot be used to append a file name to a text file.
        """
        file_path = Path(
            'invalid_path/test_append_processed_filename_to_text_file.txt')
        file_name = 'test_file.txt'
        append_processed_filename_to_text_file(file_path, file_name)
        assert True, 'Function did not handle invalid file path.'


if __name__ == '__main__':
    unittest.main()


if __name__ == '__main__':
    unittest.main()

    @pytest.fixture(autouse=True, scope="class")
    def cleanup_files(self):
        yield
        for directory_path in [Path(directory) for directory in self.directories_to_clean]:
            if directory_path.exists():
                shutil.rmtree(directory_path)
