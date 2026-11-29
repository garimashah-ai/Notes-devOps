import os
import sys

# Add project root directory to sys.path so 'app' can be imported by Vercel
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.config import Config

# Vercel looks for the WSGI application callable named 'app'
app = create_app(Config)
