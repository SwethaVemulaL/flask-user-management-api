import sqlite3

def database_connection():
   con= sqlite3.connect('Register.db')
   con.row_factory=sqlite3.Row
   return con
def Register_Table():
   with database_connection() as conn:
      cur=conn.cursor()
      cur.execute(""" 
                    create table if not exists users(
                    id integer primary key autoincrement,
                    username text unique not null,
                    password text not null  )""")
      conn.commit()

