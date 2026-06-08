import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    USE_OPENAI = os.getenv('USE_OPENAI', 'false').lower() == 'true'
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
    LOCAL_EMBEDDING_MODEL = os.getenv('LOCAL_EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'data/uploads')
    REPORT_FOLDER = os.getenv('REPORT_FOLDER', 'reports/generated')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH_MB', '10')) * 1024 * 1024
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
