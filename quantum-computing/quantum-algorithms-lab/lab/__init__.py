"""Quantum algorithms, noise and control flow, each one checked against its formula."""

import os

# pyQuil looks for the virtual machine at port 5000, which macOS already uses.
os.environ.setdefault("QCS_SETTINGS_APPLICATIONS_QVM_URL", "http://127.0.0.1:5001")
