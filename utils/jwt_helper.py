import jwt
from datetime import datetime,timedelta
#SECREATE_KEY="mysecurekey"
from config import AppConfig

def access_token(username,role):
    return jwt.encode(
        {
            "username":username,
            "role":role,
            "exp":datetime.now()+timedelta(minutes=15)
        },AppConfig.SECREAT_KEY,algorithm="HS256"
    )
def refresh_token(username):
    return jwt.encode(
        {
            "username":username,
            "exp":datetime.now()+timedelta(days=30)
        },AppConfig.SECREAT_KEY,algorithm="HS256"
    )