import os
import runpy
import sys
import unittest
from unittest.mock import MagicMock, patch


class TestFolderSelection(unittest.TestCase):
    def setUp(self):
        self.dialog = MagicMock()
        modules = {"tkinter": MagicMock(), "tkinter.filedialog": self.dialog}
        self.enterContext(patch.dict(sys.modules, modules))
        self.walk = self.enterContext(patch("os.walk", return_value=[]))
        self.enterContext(patch("time.sleep"))

    def run_converter(self, *args):
        with patch.object(sys, "argv", ["heicconvert.py", *args]):
            runpy.run_module("heicconvert", run_name="__main__")

    def test_cancel_exits_without_scanning(self):
        self.dialog.askdirectory.return_value = ""
        with self.assertRaises(SystemExit) as exit_context:
            self.run_converter()

        self.assertEqual(exit_context.exception.code, 0)
        self.dialog.askdirectory.assert_called_once()
        self.walk.assert_not_called()

    def test_selected_folder_is_scanned(self):
        self.dialog.askdirectory.return_value = "Family photos"
        self.run_converter()
        self.walk.assert_called_once_with("Family photos")

    def test_explicit_current_directory_skips_picker(self):
        self.run_converter(os.curdir)
        self.dialog.askdirectory.assert_not_called()
        self.walk.assert_called_once_with(os.curdir)
