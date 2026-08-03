from flask import Flask,request,jsonify,Blueprint
from Register_function import *
import jwt
SECRET_KEY="mysecurekey"
reg=Blueprint('registerdata',__name__)
@reg.route('/registerpage',methods=['POST'])
def regi():
    user=request.get_json()
    username=user.get("username")
    password=user.get("password")
    result,status=Register_user(username,password)
    return jsonify(result),status
@reg.route('/loginpage',methods=['POST'])
def log():
    user=request.get_json()
    username=user.get("username")
    password=user.get("password")
    result,status=login_user(username,password)
    return jsonify(result),status
@reg.route('/profile',methods=['GET'])
def pro():
    token=request.headers.get("Authorization")
    if not token:
        return{
            "message":"token missing"
        },401
    try:
        payload=jwt.decode(
            token,SECRET_KEY,algorithms=["HS256"]
        )
        return{
            "username":payload["username"],
            "message":"Access Granted"
        },200
    except jwt.ExpiredSignatureError:
        return{
            "message":"Token expired"
        },401
    except jwt.InvalidTokenError:
        return {
            "message":"Invalied Token"
        },401
    



 
