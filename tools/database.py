import sqlite3

class DatabaseTool:

    def __init__(self, db_path="restaurant.db"):
        self.db_path = db_path

    def execute_query(self, query: str, params: tuple = ()) -> list:
        """
        Execute a SQL query and return the results.

        Args:
            query: The SQL query to execute.
            params: A tuple of parameters to pass to the query.

        Returns:
            A list of tuples containing the query results.
        """

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(query, params)
        results = cursor.fetchall()

        conn.close()
        return results