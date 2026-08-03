from flask import Flask,request,blueprints
from user_routes import userdb
import logging_config
from flasgger import Swagger
from error_handler import exception_error_handler
#import os
#from dotenv import load_dotenv
from Table_data import *
#load_dotenv()
#se=os.getenv("SECRET_KEY")
from config import AppConfig
app=Flask(__name__)
Swagger(app)
exception_error_handler(app)
app.register_blueprint(userdb)
table()
app.config.from_object(AppConfig)
if __name__=="__main__":
    app.run(debug=True)

