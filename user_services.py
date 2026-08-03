from Table_data import database
import logging
import bcrypt
import sqlite3
import os
import re
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import jwt
from utils.jwt_helper import (access_token,refresh_token)
from datetime import datetime,timedelta
#import os
#from dotenv import load_dotenv
#load_dotenv()
#SECREAT_KEY=os.getenv("SECRET_KEY")
from error_handler import exception_error_handler
from exceptions import (UserAlreadyExists,InvalidCredentials,UserNotFound)
from config import AppConfig
from flask import current_app,send_from_directory
from validation_handler import validation
import secrets
def register_service(username,password,role):
    validation_error=validation(username,password,role)
    if validation_error:
        return {"message":validation_error},404
    role=role.capitalize()
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select * from Users where username=?",(username,))
            user=cur.fetchone()
            if user:
                raise UserAlreadyExists("User already registered")
                #return{"message":"user already registered"},400
            valid=bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            )
            cur.execute("insert into Users(username,password,role)values(?,?,?)",(username,valid.decode('utf-8'),role))
            logging.info(f"New user successfully registered :{username}")
            return{
                "username":username,
                "message":"user sucessfully registered"
            },201
    #except UserAlreadyExists as e:
        #logging.error(str(e))
        #return {'message':str(e)},400       
    except sqlite3.Error as e:
        logging.error(str(e))
        return { 'message':str(e)},500    
def login_service(username,password):
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select * from Users where username=?",(username,))
            user=cur.fetchone()
            if not user:
                logging.warning(f"login failed: {username}")
                raise InvalidCredentials("User not existed")
                #return{"message":"user not existed"},400
            valid=bcrypt.checkpw(
                password.encode('utf-8'),
                user['password'].encode('utf-8')
            )
            if not valid:
                logging.warning(f"login failed:{username} password incorrect")
                return{
                    "message":"password incorrect"
            
                },400
            """
            Access_token=jwt.encode({
                "username":user['username'],
                "role":user['role'],
                "exp":datetime.now()+timedelta(minutes=15)
            },
            SECREAT_KEY,algorithm='HS256')
            Refresh_token=jwt.encode(
                {
                    "username":user["username"],
                    "exp":datetime.now()+timedelta(days=30)
                },SECREAT_KEY,algorithm='HS256'
            )

            """
            Access_token = access_token(
                user["username"],
                user["role"]
            )
            Refresh_token = refresh_token(
                user["username"]
            )
            logging.info(f"login sucessfull:{username}")
            return{
                'message':"login successfully",
                "Access_token":Access_token,
                "Refresh_token":Refresh_token

            },200
    #except InvalidCredentials as e:
        #logging.error(str(e))
        #return {"message":str(e)},400
    except sqlite3.Error as e:
        logging.error(str(e))
        return {
            "message":str(e)
        },500
def user_limit_service(page,limit):
    try:
        with database() as conn:
            cur=conn.cursor()
            offset=(page-1)*limit
            cur.execute("select id, username, role from Users limit ? offset ?",(limit,offset))
            users=cur.fetchall()
            result=[]
            for user in users:
                result.append({
                    "id":user["id"],
                    "username":user["username"],
                    "role":user["role"]
                })
            return result,200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)}
def user_name(username):
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select id, username, role from Users where username like ?",(f'%{username}%',))
            users=cur.fetchall()
            result=[]
            for user in users:
                result.append({
                    "id":user["id"],
                    "username":user["username"],
                    "role":user["role"]
                })
            return (result),200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)}
def user_order(order):
    try:
        with database() as conn:
            cur=conn.cursor()
            if order.lower()=="desc":
                query="select id, username, role from Users order by username desc"
            else:
                query="select id, username, role from Users order by username asc"
            cur.execute(query)
            users=cur.fetchall()
            result=[]
            for user in users:
                result.append({
                    "id":user["id"],
                    "username":user["username"],
                    "role":user["role"]
                })
            return (result),200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500
def user_role(role):
    try:
        with database() as conn:
            cur=conn.cursor()
            role=role.lower()
            cur.execute("select id, username, role from Users where lower(role)=?",(role,))
            users=cur.fetchall()
            result=[]
            for user in users:
                result.append({
                    "id":user["id"],
                    "username":user["username"],
                    "role":user["role"]
                })
            return (result),200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500
def user_count():
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select count(*) from Users")
            total_users=cur.fetchone()[0]
            cur.execute("select count(*) from Users where role='Admin'")
            total_adminusers=cur.fetchone()[0]
            cur.execute("select count(*) from Users where role='User'")
            total_role_users=cur.fetchone()[0]
            return{
                "total_users":total_users,
                "total_admin_users":total_adminusers,
                "total_role_users":total_role_users
            },200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500
def count_role(role):
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select count(*) from Users where lower(role)=?",(role.lower(),))
            count=cur.fetchone()[0]
            return{"count":count},200
    except sqlite3.Error as e:
        logging.error(str(e))
        return{"message":str(e)},500
def get_user_id(userid):
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select id, username, role from Users where id=?",(userid,))
            user=cur.fetchone()
            if not user:
                logging.warning(f"user not found {userid}")
                raise UserNotFound("User not Found")
            return{
                "id":user["id"],
                "username":user["username"],
                "role":user["role"]
            },200
    except sqlite3.Error as e:
        logging.error(str(e))
        return{"message":str(e)},500
def multi_filter_services(role,username):
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("""select id, username, role from Users where lower(role)=? and lower(username) like ? """,(role.lower(),f'%{username.lower()}%'))
            users=cur.fetchall()
            result=[]
            for use in users:
                result.append({
                    "id":use["id"],
                    "username":use["username"],
                    "role":use["role"]
                })
            return (result),200
    except sqlite3.error as e:
        logging.error(str(e))
        return {"message":str(e)},500
def insert_column():
    try:
        with database() as conn:
            cur=conn.cursor()
            #query=("alter table Users add column status text default 'Active'")
            #query=("alter table Users drop column profile_image")
            #query=("alter table Users add column create_at text")
            #query=("alter table Users add column profile_image text")
            #query=("alter table Users add column email text")
            #query=('alter table Users add column reset_otp text')
            #query=('alter table Users add column expair_time text')
            #query=('alter table Users add column otp_validated Integer default 0')
            #query=('alter table Users add column otp_last_sent text')
            query=('alter table Users add column otp_attempts integer default 0')
            cur.execute(query)
            return{"message":"successfully added"},200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500  

def inactive_user(id):
    try:
        with database() as conn:
            cur=conn.cursor()
            query=("""update Users set status = 'Inactive' where id=?""")
            cur.execute(query,(id,))
            conn.commit()
            if cur.rowcount==0:
                return {"message":"user not found"},404
            return{"message":"User marked as successfully inactivated"},200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500   
def get_active_user():
    try:
        with database() as conn:
            cur=conn.cursor()
            query=("select id, username, role, status from Users where lower(status)='active'")
            cur.execute(query)
            users=cur.fetchall()
            result=[]
            for user in users:
                result.append({
                    "id":user["id"],
                    "username":user["username"],
                    "role":user["role"],
                    "status":user["status"]
                })
            return result,200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500
def set_active_service(id):
    try:
        with database() as conn:
            cur=conn.cursor()
            query="update Users set status='Active' where id=?"
            #query="update Users set email='vivek@gmail.com' where id=?"
            user=cur.execute(query,(id,))
            if user.rowcount==0:
                return{"message":"user not found"},404
            return{"message":"user activated successfully"},200

    except sqlite3.Error as e:
        logging.error(str(e))
        return{"message":str(e)},500
def update_date_service():
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("update Users set create_at= DATE('now')")
            conn.commit()
            return{"message":"Today's date added"},200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500

def date_check_service(from_date,to_date):
    try:
        with database() as conn:
            cur=conn.cursor()
            if from_date and to_date:
                query=("select * from Users where create_at between ? and ?")
                cur.execute(query,(from_date,to_date))
            elif from_date:
                query=("select * from Users where create_at >= ?")
                cur.execute(query,(from_date,))
            elif to_date:
                query=("select * from Users where create_at <= ?")
                cur.execute(query,(to_date,))
            else:
                cur.execute("select * from Users where create_at")
            users=cur.fetchall()
            result=[]
            for user in users:
                result.append({
                    "id":user["id"],
                    "username":user["username"],
                    "role":user["role"],
                    "status":user["status"],
                    "created_at":user["create_at"]
                    })
            return result,200
    except sqlite3.Error as e:
        logging.error(str(e))
        return {"message":str(e)},500
def file_service(file):
    if not file:
        return {"message":"file is required"},400
    filename=secure_filename(file.filename)
    filepath=os.path.join(current_app.config["UPLOAD_FOLDER"],filename)
    file.save(filepath)
    return{
        "message":"file uploaded successfully",
        "file":filename
    },200
def image_service(file,id):
    if not file or file.filename=="":
        return {"message":"image is required"},400
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select id from Users where id=?",(id,))
            user=cur.fetchone()
            if user is None:
                return{"message":"user not found"},404
            filename=secure_filename(file.filename)
            filepath=os.path.join(current_app.config["UPLOAD_FOLDER"],filename)
            file.save(filepath)
            cur.execute("update Users set profile_image=? where id=?",(filepath,id))
            conn.commit()
            return{
                "message":"image successfully saved",
                "image":filename,
                "user":id
            },200

    except sqlite3.Error as e:
        return{"message":str(e)},500

AllowedExtensions={'png','jpg','jpeg'}
def allowed_service(filename):
    return (
        "." in filename
        and filename.rsplit('.',1)[1].lower() in AllowedExtensions
    )
def image_service_file(file,id):
    try:
        if not file or file.filename=='':
            return {"message":"file is required"},400
        with database() as conn:
            cur=conn.cursor()
            if not allowed_service(file.filename):
                return{"message":" only accepted (png,jpg,jpeg) "},400
            cur.execute("select id from Users where id=?",(id,))
            user=cur.fetchone()
            if user is None:
                return{"message":"User not found"},404
            original_filename=secure_filename(file.filename)
            filename=f"user_{id}_{original_filename}"
            upload_folder=current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_folder,exist_ok=True)  
            file_path=os.path.join(upload_folder,filename)
            file.save(file_path)
            cur.execute("update Users set profile_image=? where id=?",(file_path,id))
            return{
                "message":"image successfully saved",
                "filename":file_path,
                "user_id":id
            } ,200       
            
    except sqlite3.Error as error:
        return{
            "message":str(error)
        },500
def max_file_size(file,id):
    if not file or file.filename=="":
        return {"message":"file is required"},400
    try:
        with database() as conn:
            cur=conn.cursor()
            if not allowed_service(file.filename):
                return{
                "message":"only accept jpg,png,jpeg"
                },400
            cur.execute("select id from Users where id=?",(id,))
            user=cur.fetchone()
            if user is None:
                return {"message":"User not found"},404
            original_filename=secure_filename(file.filename)
            filename=f"user_{id}_{original_filename}"
            upload_folder=current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_folder,exist_ok=True)
            filepath=os.path.join(upload_folder,filename)
            file.save(filepath)
            cur.execute("update Users set profile_image=? where id=?",(filepath,id))
            conn.commit()
            return{
                "message":"file saved successfully",
                "filpath":filepath,
                "user_id":id
            },200
    except sqlite3.Error as e:
        return {
            "message":str(e)
        },500
def old_service_del(file,id):
    if not file or file.filename=="":
        return {"message":"file is required"},400
    try:
        with database() as conn:
            cur=conn.cursor()
            if not allowed_service(file.filename):
                return{"message":"accepted only jpg,png,jpng"},400
            cur.execute("select profile_image from Users where id=?",(id,))
            user=cur.fetchone()
            if user is None:
                return {"message":"user not found"},404
            old_image=user['profile_image']
            if old_image and os.path.exists(old_image):
                os.remove(old_image)
            original_filename=secure_filename(file.filename)
            filename=f'user_{id}_{original_filename}'
            upload_folder=current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_folder,exist_ok=True)
            filepath=os.path.join(upload_folder,filename)
            file.save(filepath)
            cur.execute("update Users set profile_image=? where id=?",(filepath,id))
            conn.commit()
            return{
                "message":"file successfully saved",
                "filepath":filepath,
                "user_id":id
            },200

    except sqlite3.Error as e:
        return {"message":str(e)},500

def del_api_user(user_id):
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select profile_image from Users where id=?",(user_id,))
            user=cur.fetchone()
            if user is None:
                return {"message":"user not found"},404
            old_image=user["profile_image"]
            if old_image and os.path.exists(old_image):
                os.remove(old_image)
            cur.execute("delete from Users where id=?",(user_id,))
            conn.commit()
            return{"message":"deleted successfully",
                   "user_id":user_id},200
    except OSError as e:
        return {"message":str(e)},500
    except sqlite3.Error as e:
        return {"message":str(e)},500

def view_data_image(user_id):
    try:
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select profile_image from Users where id=?",(user_id,))
            user=cur.fetchone()
            if user is None:
                return{"message":"user not defind"},404
            filepath=user["profile_image"]
            if not filepath:
                return{"message":"image file not uploaded database"},404
            uploaded_folder=current_app.config["UPLOAD_FOLDER"]
            folder_filename=os.path.exists(filepath)
            if not folder_filename:
                return{"message":" image file not uploaded"},404
            filename=os.path.basename(filepath)
            return send_from_directory(
                uploaded_folder,
                filename,
                as_attachment=False
            )
    except sqlite3.Error as e:
        return {"message":str(e)},500
def change_password_service(data):
    try:
        email=data.get("email")
        old_password=data.get("old_password")
        new_password=data.get("new_password")
        if not email or not old_password or not new_password:
            return{"message":"data should not be empty"},400
        if old_password==new_password:
            return {"message":"new password should be different"},400
        with database() as conn:
            cur=conn.cursor()
            cur.execute("select id, password from Users where email=?",(email,))
            user=cur.fetchone()
            if user is None:
                return{"message":"user not found"},404
            password=user["password"]
            check_password_match=bcrypt.checkpw(
                old_password.encode("utf-8"),
                password.encode("utf-8")
            )
            if not check_password_match:
                return{"message":"old password incorrect try to check"},400
            store_password=bcrypt.hashpw(
                new_password.encode('utf-8'),
                bcrypt.gensalt()
            )
            cur.execute("update Users set password=? where email=?",(store_password.decode('utf-8'),email))
            conn.commit()
            return{
                "message":"new password successfully updated",
                "email":email
            },200

    except sqlite3.Error as e:
        return {"message":str(e)},500
    except Exception as e:
        return{"message":str(e)},500
def forget_service(data):
    email=data.get("email")
    if not email:
        return{"message":"email is required"},404
    try:
        with database() as conn:
            cur=conn.cursor()
            email=email.strip().lower()
            cur.execute("select id,otp_last_sent from Users where lower(email)=?",(email,))
            user=cur.fetchone()
            if user is None:
                return{"message":"user not found"},404
            otp_sent=user['otp_last_sent']
            if otp_sent:
                next_otp=datetime.strptime(
                                otp_sent,
                                "%Y-%m-%d %H-%M-%S"
                            )
                next_otp_sent=next_otp+timedelta(seconds=60)
                if datetime.now() < next_otp_sent:
                    return{"message":"please wait atleast 60 sec"},429
            otp=str(secrets.randbelow(900000)+100000)
            otp_expire_time=(datetime.now()+timedelta(minutes=5)).strftime(
                "%Y-%m-%d %H:%M:%S")
            otp_sent_last=(datetime.now()).strftime("%Y-%m-%d %H-%M-%S")
            cur.execute("update Users set reset_otp=?,expair_time=?,otp_validated=0,otp_last_sent=?,otp_attempts=0 where lower(email)=?",(otp,otp_expire_time,otp_sent_last,email))
            conn.commit()
            return{"message":"successfully generated otp",
                   "otp":otp},200
    except sqlite3.Error as e:
        return{"message":str(e)},500
    except Exception as e:
        return {"message":str(e)},500
def validate_service(data):
    email=data.get("email")
    entered_otp=data.get("otp")
    if not email or not entered_otp:
        return{"message":"Email and otp must be required"},400
    try:
        with database() as conn:
            cur=conn.cursor()
            email=email.strip().lower()
            entered_otp=str(entered_otp).strip()
            email_pattern=AppConfig.EMAIL_PATTERN
            if not re.fullmatch(email_pattern,email):
                return{"message":"Invalid Email format"},400
            if not (entered_otp).isdigit():
                return{"message":"OTP must contains digits only"},400
            if len(entered_otp)!=6:
                return{"message":"otp must contains 6 digits"},400
            cur.execute("select reset_otp,expair_time,otp_attempts from Users where lower(email)=?",(email,))
            user=cur.fetchone()
            if user is None:
                return{"message":"user not found"},404
            stored_otp=user['reset_otp']
            expair=user['expair_time']
            otp_attempt=user['otp_attempts']
            if otp_attempt >= 3:
                return{
                    "message":"Maximum otp validation received .please reset the otp"
                },429
            if not stored_otp or not expair:
                return{"message":"please generate otp"},400
            if entered_otp != stored_otp:
                otp_attempt+=1
                cur.execute("update Users set otp_attempts=? where lower(email)=?",(otp_attempt,email))
                conn.commit()
                remaining_otp=3-otp_attempt
                if remaining_otp <= 0:
                    return{"message":"maximum otp reached. please reset "},429
                return{"message":"otp incorrect",
                        "remaining_otp":remaining_otp},400
            expair_time_date=datetime.strptime(
                expair,
                "%Y-%m-%d %H:%M:%S"
            )
            if datetime.now() > expair_time_date:
                cur.execute("update Users set reset_otp=NULL,expair_time=NULL,otp_validated=0 where lower(email)=?",(email,))
                conn.commit()
                return{"message":"otp Expired"},400
            cur.execute("update Users set otp_validated=1,otp_attempts=0 where lower(email)=?",(email,))
            conn.commit()
            return{"message":"successfully validated"},200
    except sqlite3.Error as e:
        return{
            "message":"datebase error",
            "message":str(e)
            },500
    except Exception as e:
        return{
            "message":"something went wrong",
            "message":str(e)
            },500   
def reset_service(data):
    email=data.get("email")
    new_password=data.get("new_password")
    re_enter_password=data.get("re_enter_password")
    if new_password != re_enter_password:
        return{"message":"Password should be same"},400
    if len(new_password)<6:
        return{"message":"minimum 6 characters required"},400
    if not email or not new_password or not re_enter_password:
        return{"message":"email, newpassword and re_enter_password must be required"},400
    email_pattern= AppConfig.EMAIL_PATTERN
    if not re.fullmatch(email_pattern,email):
        return{"message":"email not valid"},400
    password_pattern=AppConfig.PASSWORD_PATTERN
    if not re.fullmatch(password_pattern,new_password):
        return{"message":"please enter valid password"},400
    try:
        with database() as conn:
            cur=conn.cursor()
            email=email.strip().lower()
            cur.execute("select expair_time,otp_validated from Users where lower(email)=?",(email,))
            user=cur.fetchone()
            if user is None:
                return{"message":"user not found"},404
            expiry=user['expair_time']
            validation=user['otp_validated']
            if not expiry:
                return{"please reset the otp"},400
            if validation !=1:
                return{"message":"please validate the otp"},400
            expire_time_date=datetime.strptime(
                expiry,
                "%Y-%m-%d %H:%M:%S"
            )
            if datetime.now()> expire_time_date:
                return{"message":"otp expaired"},400
            re_password=bcrypt.hashpw(
                new_password.encode('utf-8'),
                bcrypt.gensalt()
            )
            cur.execute("update Users set password=?,reset_otp=NULL,expair_time=NULL,otp_validated=0 where lower(email)=?",(re_password.decode('utf-8'),email))
            conn.commit()
            return{"message":"password successfully changed"},200
    except sqlite3.Error as e:
        return{
            "message":"database error",
            "message":str(e)
        },500
    except Exception as e:
        return{
            "message":"something went wrong",
            "message":str(e)
        },500
            
    






    

    




            
                
                
            
            
        
            
            
