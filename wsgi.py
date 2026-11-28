"""PythonAnywhere WSGI entrypoint: import the Flask application."""
import sys
from pathlib import Path
PROJECT = Path(__file__).resolve().parent
if str(PROJECT) not in sys.path: sys.path.insert(0,str(PROJECT))
from app import app as application
