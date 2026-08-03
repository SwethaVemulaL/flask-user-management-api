import os
from dotenv import load_dotenv
load_dotenv()
class AppConfig:
    SECREAT_KEY=os.getenv("SECRET_KEY")
    UPLOAD_FOLDER="uploads"
    MAX_CONTENT_LENGTH=2*1024*1024
    EMAIL_PATTERN=r"^[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    PASSWORD_PATTERN=r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@#$%^&*+-]).{8,}$"