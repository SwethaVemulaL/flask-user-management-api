import bcrypt
import jwt
from datetime import datetime,timedelta
from User_reg_table import *
SECRET_KEY="mysecurekey"
def Register_user(username,password):
    try:
        with database_connection() as con:
            cur=con.cursor()
            cur.execute("select * from users where username=?",(username,))
            user=cur.fetchone()
            if user:
                return {"message":"User already exists"},400
            hash_password=bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            )
            cur.execute("insert into users (username,password) values(?,?)",
                        (username,hash_password.decode('utf-8')))
            con.commit()
            return {"message":"user registered successfully"},201
    except sqlite3 as e:
        return {
            "message":str(e)
        },500
def login_user(username,password):
    try:
        with database_connection() as conn:
            cur=conn.cursor()
            cur.execute("select * from users where username=?",(username,))
            user=cur.fetchone()
            if not user:
                return{
                    "message":"invalid username & password"
                },401
            valid=bcrypt.checkpw(
                password.encode('utf-8'),
                user["password"].encode('utf-8')
            )
            if not valid:
                return{
                    "message":"Invalid username & password"
                },401
            #else:
                return {
                    "message":"Login Successfull"
                },200
            token=jwt.encode(
                {
                    "username":username,
                    "exp":datetime.now()+timedelta(hours=1)
                },
                SECRET_KEY,
                algorithm="HS256"
            )
            return{
                "message":"login Successfully",
                "token":token
            },200
            
    except sqlite3 as e:
        return {"message":str(e)},500


    
