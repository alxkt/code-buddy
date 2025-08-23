# tests.py

import unittest
from functions.get_files_info import get_files_info


class TestGetFilesInfo(unittest.TestCase):
    # def setUp(self):
    #    self.calculator = Calculator()

    def test_directory_calculator(self):
        result = get_files_info("calculator", ".")
        self.assertEqual(
            result,
            "Result for current directory:\n"
            " - main.py: file_size=575 bytes, is_dir=False\n"
            " - tests.py: file_size=1342 bytes, is_dir=False\n"
            " - pkg: file_size=4096 bytes, is_dir=True"
        )
    
    def test_directory_calculator_pkg(self):
        result = get_files_info("calculator", "pkg")
        self.assertEqual(
            result,
            "Result for 'pkg' directory:\n"
            " - calculator.py: file_size=1737 bytes, is_dir=False\n"
            " - render.py: file_size=766 bytes, is_dir=False"
        )

    def test_directory_bin(self):
        result = get_files_info("calculator", "/bin")
        self.assertEqual(
            result,
            f'Error: Cannot list "/bin" as it is outside the permitted working directory' 
        )

    def test_directory_parent(self):
        result = get_files_info("calculator", "../")
        self.assertEqual(
            result,
            f'Error: Cannot list "../" as it is outside the permitted working directory'
        )

if __name__ == "__main__":
    unittest.main()