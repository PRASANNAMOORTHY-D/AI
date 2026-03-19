import mysql.connector
import os
global cnx
global isInserted

cnx = None

def _connect():
    """
    Lazily connect to MySQL so the Flask app can start even
    when the database isn't configured on a machine yet.
    """
    global cnx
    if cnx is not None and getattr(cnx, "is_connected", lambda: False)():
        return cnx

    host = os.getenv("QUIZO_DB_HOST", "localhost")
    user = os.getenv("QUIZO_DB_USER", "root")
    password = os.getenv("QUIZO_DB_PASSWORD", "root")
    database = os.getenv("QUIZO_DB_NAME", "quizo")

    try:
        cnx = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database,
        )
        return cnx
    except Exception as e:
        cnx = None
        print(
            "Database connection failed. Set env vars QUIZO_DB_HOST, QUIZO_DB_USER, "
            "QUIZO_DB_PASSWORD, QUIZO_DB_NAME. Error:",
            e,
        )
        return None

def get_all_details():
    conn = _connect()
    if conn is None:
        return
    cursor = conn.cursor()

    query = ("SELECT * FROM quizo.sign_up")
    cursor.execute(query)

    rows = cursor.fetchall()

    for row in rows:
        print(row)
    cursor.close()
    return

def insert_signup(email, username, password):
    try:
        conn = _connect()
        if conn is None:
            return -1
        #Create a cursor object
        cursor = conn.cursor()

        query = "INSERT INTO quizo.sign_up (email, username, password) VALUES (%s, %s, %s)"
        # query2 = "INSERT INTO quizo.login_credentials () VALUES ()"
        
        cursor.execute(query, (email, username, password))
        conn.commit()
        cursor.close()
        print("Sign-Up data credentials inserted successfully!")
        return 1

    except mysql.connector.Error as err:
        print("Error inserting the order item:", err)
        #Rollback changes if necessary
        if cnx is not None:
            cnx.rollback()
        return -1
    
    except Exception as e:
        print(f"An error occurred: {e}")
        #Rollback changes if necessary
        if cnx is not None:
            cnx.rollback()
        return -1
    return None

def search_login_credentials(email, password):
    conn = _connect()
    if conn is None:
        return False
    #Create a cursor object
    cursor = conn.cursor()

    query = ("SELECT email,password FROM quizo.sign_up where email=%s and password=%s")
    cursor.execute(query, (email, password))
    rows = cursor.fetchall()
    cursor.close()
    if rows:
        print("Data found")
        return True
    else:
        print("No data found.")
    return False


if __name__ == "__main__":
    print(get_all_details())
    # print(search_login_credentials('kumar1166@gmail.com', 'Kris@2223'))
    # insert_signup('kumar1166@gmail.com', 'kris6', 'Kris@2223')
    # print(get_all_details())