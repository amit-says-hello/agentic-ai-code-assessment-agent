"""Bootstrap helper that ensures all prescribed tools resolve dependencies strictly from Tools/vendor/."""
import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
VENDOR_DIR = os.path.join(TOOLS_DIR, "vendor")
if os.path.isdir(VENDOR_DIR) and VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)
