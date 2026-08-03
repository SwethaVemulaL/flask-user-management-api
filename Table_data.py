import sqlite3

def database():
    con=sqlite3.Connection('database_data.db')
    con.row_factory=sqlite3.Row
    return con
def table():
    with database() as conn:
        cur=conn.cursor()
        cur.execute("""create table if not exists Users(
                      id integer primary key autoincrement,
                      username text unique not null,
                      password text not null,
                      role text not null)""")
      
        conn.commit()