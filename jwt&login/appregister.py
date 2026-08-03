import sqlite3
from flask import Flask
from User_reg_table import *
from user_route import *
app=Flask(__name__)
app.register_blueprint(reg)
Register_Table()

if __name__=='__main__':
    app.run(debug=True) 