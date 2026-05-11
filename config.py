import os

class Config:
    SECRET_KEY = 'super-secret-alzheimer-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///alzheimer_db.sqlite3'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max limit
