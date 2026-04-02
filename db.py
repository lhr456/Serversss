import pymysql

class DB:
    def __init__(self):
        self.config = {
            "host": "localhost",
            "user": "root",
            "password": "aaaaaaa1234567",
            "database": "memorial_system",
            "charset": "utf8mb4"
        }

    def get_conn(self):
        return pymysql.connect(**self.config)

    def query_one(self, sql, params=None):
        conn = self.get_conn()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        result = cursor.fetchone()

        cursor.close()
        conn.close()
        return result

    def query_all(self, sql, params=None):
        conn = self.get_conn()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        result = cursor.fetchall()

        cursor.close()
        conn.close()
        return result

    def execute(self, sql, params=None):
        conn = self.get_conn()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()

        cursor.close()
        conn.close()