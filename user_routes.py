from flask import Flask,request,jsonify,Blueprint,send_from_directory,current_app,Response
from user_services import *
from functools import wraps
import jwt
#import os
#from dotenv import load_dotenv
from datetime import datetime,timedelta
from config import AppConfig
#load_dotenv()
userdb=Blueprint('userdbone',__name__)
#SECREAT_KEY=os.getenv("SECRET_KEY")
@userdb.route('/register',methods=['POST'])
def regist():
    data=request.get_json()
    username=data.get("username")
    password=data.get("password")
    role=data.get("role")
    result,status=register_service(username,password,role)
    return jsonify(result),status
@userdb.route('/login',methods=['POST'])
def login_page():
    """
    user login api
    ---
    tags:
        - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
            type: object
            properties:
                username:
                    type: string
                    example: Vikas
                password:
                    type: string
                    example: Vikas@123
    responses:
        200:
            description: Login successfull
        401:
            description: Invalied username or password
    """
    data=request.get_json()
    username=data.get("username")
    password=data.get("password")
    result,status=login_service(username,password)
    return jsonify(result),status

def target_required(func):
    @wraps(func)
    def wrapper(*args,**kwargs):
        token=request.headers.get("Authorization")
        if not token:
            return {"message":"token missing"},401
        try:
            payload=jwt.decode(token,AppConfig.SECREAT_KEY,algorithms="HS256")
            return func(payload,*args,**kwargs)
        except jwt.InvalidTokenError:
            return {"message":"Token not valied"},401
    return wrapper
@userdb.route('/profile',methods=['GET'])
@target_required
def profile_route(payload):
    return{
        "message":"Access granted",
        "username":payload["username"]
    }
@userdb.route('/admin',methods=['GET'])
@target_required
def admin_route(payload):
    if payload['role']!='Admin':
        return{"message":"access denied"},403
    return{
        "message":"Access Granted",
        "username":payload['username']
    },200
@userdb.route('/update/<int:id>',methods=['PUT'])
@target_required
def edit(payload,id):
    if payload['role']!='Admin':
        return{'message':'Access denied'},403
    data=request.get_json()
    username=data.get("username")
    with database() as conn:
        cur=conn.cursor()
        cur.execute("update Users set username=? where id=?",(username,id))
        conn.commit()
        logging.info(f"successfully updated {username} user id {id}")
        return{
                "message":"Updated successfully"
            },200
@userdb.route('/delete/<int:id>',methods=['DELETE'])
@target_required
def deli(payload,id):
    if payload['role']!='Admin':
        return {'message':'Acesss denied'},403
    with database() as con:
        cur=con.cursor()
        cur.execute("select * from Users where id=?",(id,))
        user=cur.fetchone()
        if not user:
            return{
                "message":"user not found"
            },400
        cur.execute("delete from Users where id=?",(id,))
        con.commit()
        logging.info(f"successfuly deleted : {payload['username']} user id {id}")
        return{
            "message":"successfully deleted"
        },200
@userdb.route('/refresh',methods=['POST'])
def refresh():
    token=request.headers.get('Authorization')
    if not token:
        return{"message":"invalied refresh token"},401
    payload=jwt.decode(token,AppConfig.SECREAT_KEY,algorithms='HS256')
    new_access_token=jwt.encode(
        {
            "username":payload["username"],
            "exp":datetime.now()+timedelta(minutes=15)
        },AppConfig.SECREAT_KEY,algorithm='HS256'
    )
    return{
        "username":payload["username"],
        "new_access_token":new_access_token
    },200
@userdb.route('/users',methods=['GET'])
def get_limit_user():
    page=int(request.args.get("page", 1))
    limit=int(request.args.get("limit", 5))
    result,status=user_limit_service(page,limit)
    return jsonify(result),status
@userdb.route("/search",methods=['GET'])
def get_name():
    username=request.args.get("username")
    result,status=user_name(username)
    return jsonify(result),status
@userdb.route("/users/sort",methods=['GET'])
def get_order():
    order=request.args.get("order","asc")
    result,status=user_order(order)
    return jsonify(result),status
@userdb.route('/users/filter',methods=['GET'])
def get_role():
    role=request.args.get("role")
    result,status=user_role(role)
    return jsonify(result),status
@userdb.route('/users/count',methods=['GET'])
def get_count():
    result,status=user_count()
    return jsonify(result),status
@userdb.route("/users/count/role",methods=['GET'])
def get_role_count():
    role=request.args.get("role")
    result,status=count_role(role)
    return jsonify(result),status
@userdb.route("/getId/<int:userid>",methods=['GET'])
def get_user_byID(userid):
    result,status=get_user_id(userid)
    return jsonify(result),status
@userdb.route("/multiFilter",methods=['GET'])
def multiple_filter():
    role=request.args.get("role")
    username=request.args.get("username")
    result,status=multi_filter_services(role,username)
    return jsonify(result),status
@userdb.route("/addcolumn",methods=['POST'])
def adding_column():
    result,status=insert_column()
    return jsonify(result),status
@userdb.route("/inactiveuser",methods=['PUT'])
def delete_temp():
    id=int(request.args.get("id"))
    result,status=inactive_user(id)
    return jsonify(result),status
@userdb.route("/active_records",methods=['GET'])
def get_records():
    result,status=get_active_user()
    return jsonify(result),status
@userdb.route("/setactive",methods=['POST'])
def set_active():
    id=request.args.get("id")
    result,status=set_active_service(id)
    return jsonify(result),status
@userdb.route("/updatedate",methods=['POST'])
def update_date():
    result,status=update_date_service()
    return jsonify(result),status
@userdb.route("/datechecker",methods=['GET'])
def date_checker():
   from_date=request.args.get("from_date")
   to_date=request.args.get("to_date")
   result,status=date_check_service(from_date,to_date)
   return jsonify(result),status
@userdb.route('/upload_file',methods=['POST'])
def file_upload():
   file=request.files.get("file")
   result,status=file_service(file)
   return jsonify(result),status
@userdb.route("/upload_image/<int:user_id>",methods=['POST'])
def image_upload(user_id):
    file=request.files.get("file")
    result,status=image_service(file,user_id)
    return jsonify(result),status
@userdb.route('/image_file/<int:user_id>',methods=['POST'])
def image_file_upload(user_id):
    file=request.files.get("file")
    result,status=image_service_file(file,user_id)
    return jsonify(result),status
@userdb.route('/filesize/<int:id>',methods=['POST'])
def file_size(id):
    file=request.files.get("file")
    result,status=max_file_size(file,id)
    return jsonify(result),status
@userdb.route('/receiving_file/<path:fileimagename>',methods=['GET'])
def get_file_server(fileimagename):
    upload_folder=current_app.config["UPLOAD_FOLDER"]
    return send_from_directory(
        upload_folder,
        fileimagename,
        as_attachment=True
    )
@userdb.route('/oldreplace/<int:id>',methods=['POST'])
def old_new(id):
    file=request.files.get("file")
    result,status=old_service_del(file,id)
    return jsonify(result),status
@userdb.route('/deleteuser/<int:user_id>',methods=['DELETE'])
def del_old(user_id):
    result,status=del_api_user(user_id)
    return jsonify(result),status
@userdb.route('/user/<int:user_id>/photo',methods=['GET'])
def view_data(user_id):
    result=view_data_image(user_id)
    if isinstance(result,tuple):
        Response,status=result
        return jsonify(Response),status
    return result
@userdb.route('/user/changepassword',methods=['PUT'])
def change_pass():
    data=request.get_json()
    result,status=change_password_service(data)
    return jsonify(result),status
@userdb.route('/forget_password',methods=['POST'])
def forget_pw():
    """
    Generate forgot-password OTP
    ---
    tags:
        - Authentication
    summary: forget password
    description: generate otp for register email address
    parameters:
        - in: body
          name: body
          required: true
          schema:
            type: object
            required:
                - email
            properties:
                email:
                    type: string
    responses:
        200:
            description: otp successfully generated
        400:
            description: invalid data
        404:
            description: User not found
        429:
            description: please wait atleast 60 sec to resend the otp
        500:
            description: internal server error
    """
    data=request.get_json(silent=True)or{}
    result,status=forget_service(data)
    return jsonify(result),status
@userdb.route('/verify_password',methods=['POST'])
def verify_pw():
    """
    Verify Password
    ---
    tags:
        - Authentication
    summary: verify password for reset
    description: validate the otp
    parameters:
        - in: body
          name: body
          required: true
          schema:
            type: object
            required:
                - email
                - otp
            properties:
                email:
                    type: string
                otp:
                    type: string
    responses:
        200:
            description: succesfully validated otp
        400:
            description: Invalid data
        404:
            description: user not found
        429:
            description: Multiple attempts please resend the otp
        500:
            description: Internal server error
    """
    data=request.get_json(silent=True)or{}
    result,status=validate_service(data)
    return jsonify(result),status
@userdb.route('/reset_password',methods=['PUT'])
def reset_pw():
    """
    Reset Password
    ---
    tags:
        - Authentication
    summary: reset the password
    description: reset the new password by using email 
    parameters:
        - in: body
          name: body
          required: true
          schema:
            type: object
            required:
                -email
                -new_password
                -re_enter_password
            properties:
                email:
                    type: string
                new_password:
                    type: string
                re_enter_password:
                    type: string
    responses:
        200:
            description: successfully reset the password
        404:
            description: user not found
        400:
            description: invalid data
        500:
            description: Internal server error
    """
    data=request.get_json(silent=True)or{}
    result,status=reset_service(data)
    return jsonify(result),status







        
        


    


