import pytest
from unittest.mock import patch
import sys

def test_entry_point_bye():
    with patch("builtins.input", side_effect=["/bye"]):
        # Temporarily import or run entry_point logic
        if "inference.entry_point" in sys.modules:
            del sys.modules["inference.entry_point"]
        try:
            import inference.entry_point
        except SystemExit:
            pass
