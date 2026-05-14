import duckdb

class DBManager:
    def __init__(self, db_path, memory_limit='4GB', threads=4):
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self.conn.execute(f"SET memory_limit = '{memory_limit}'")
        self.conn.execute(f"SET threads = {threads}")
        self.conn.execute("SET enable_progress_bar = false")
    
    def load_csv_to_table(self, csv_path, table_name):
        # DuckDB can read CSV directly
        query = f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM read_csv_auto('{csv_path}')"
        self.conn.execute(query)
    
    def get_columns(self, table_name):
        result = self.conn.execute(f"DESCRIBE {table_name}")
        return [row[0] for row in result.fetchall()]
    
    def execute_query(self, query):
        return self.conn.execute(query)
    
    def close(self):
        self.conn.close()