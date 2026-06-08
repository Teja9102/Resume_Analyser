import os

def allowed_file(filename: str, allowed_extensions: set) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def get_extension(path: str) -> str:
    return os.path.splitext(path)[1].lower().replace('.', '')
