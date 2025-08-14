import os
import sys

# add your project directory to the sys.path
project_root = os.path.dirname(__file__)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# load env variables
env_path = os.path.join(project_root, '.env')
with open(env_path) as f:
    key = f.read().strip().split('=', 1)[1]
    os.environ['GOOGLE_AI_API_KEY'] = key

# import your FastAPI app and wrap it as a WSGI app via Uvicorn
from app import app  # your FastAPI instance
from uvicorn.middleware.wsgi import WSGIMiddleware
application = WSGIMiddleware(app)