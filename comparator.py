import duckdb

class Comparator:
    def __init__(self, db_manager, primary_key, exclude_columns):
        self.db = db_manager
        self.primary_key = primary_key
        self.exclude_columns = exclude_columns
        self.table_a = 'csv_a'
        self.table_b = 'csv_b'
    
    def prepare_tables(self, csv1, csv2):
        self.db.load_csv_to_table(csv1, self.table_a)
        self.db.load_csv_to_table(csv2, self.table_b)
        
        # Add row_hash column: hash of all columns except PK and exclude
        cols_a = self.db.get_columns(self.table_a)
        cols_b = self.db.get_columns(self.table_b)
        # Assume same columns, but to be safe, intersect
        common_cols = [c for c in cols_a if c in cols_b and c not in self.primary_key and c not in self.exclude_columns]
        
        if common_cols:
            hash_expr = " || ".join([f"CAST({c} AS VARCHAR)" for c in common_cols])
            self.db.execute_query(f"ALTER TABLE {self.table_a} ADD COLUMN row_hash VARCHAR")
            self.db.execute_query(f"UPDATE {self.table_a} SET row_hash = MD5({hash_expr})")
            self.db.execute_query(f"ALTER TABLE {self.table_b} ADD COLUMN row_hash VARCHAR")
            self.db.execute_query(f"UPDATE {self.table_b} SET row_hash = MD5({hash_expr})")
        else:
            # If no columns to compare, add empty hash
            self.db.execute_query(f"ALTER TABLE {self.table_a} ADD COLUMN row_hash VARCHAR")
            self.db.execute_query(f"UPDATE {self.table_a} SET row_hash = ''")
            self.db.execute_query(f"ALTER TABLE {self.table_b} ADD COLUMN row_hash VARCHAR")
            self.db.execute_query(f"UPDATE {self.table_b} SET row_hash = ''")
        
        # Create indexes for performance
        pk_index_a = f"CREATE INDEX idx_{self.table_a}_pk ON {self.table_a} ({', '.join(self.primary_key)})"
        pk_index_b = f"CREATE INDEX idx_{self.table_b}_pk ON {self.table_b} ({', '.join(self.primary_key)})"
        self.db.execute_query(pk_index_a)
        self.db.execute_query(pk_index_b)
    
    def find_differences(self):
        pk_join = " AND ".join([f"a.{pk} = b.{pk}" for pk in self.primary_key])
        
        # Orphans: in A not in B
        orphan_query = f"""
        CREATE OR REPLACE TABLE orphans AS
        SELECT a.* FROM {self.table_a} a
        WHERE NOT EXISTS (SELECT 1 FROM {self.table_b} b WHERE {pk_join})
        """
        self.db.execute_query(orphan_query)
        
        # Additions: in B not in A
        addition_query = f"""
        CREATE OR REPLACE TABLE additions AS
        SELECT b.* FROM {self.table_b} b
        WHERE NOT EXISTS (SELECT 1 FROM {self.table_a} a WHERE {pk_join})
        """
        self.db.execute_query(addition_query)
        
        # Mismatches: same PK, different row_hash
        mismatch_query = f"""
        CREATE OR REPLACE TABLE mismatches AS
        SELECT a.*, b.* FROM {self.table_a} a
        JOIN {self.table_b} b ON {pk_join}
        WHERE a.row_hash != b.row_hash
        """
        self.db.execute_query(mismatch_query)
    
    def get_stats(self):
        stats = {}
        stats['orphans'] = self.db.execute_query("SELECT COUNT(*) FROM orphans").fetchone()[0]
        stats['additions'] = self.db.execute_query("SELECT COUNT(*) FROM additions").fetchone()[0]
        stats['mismatches'] = self.db.execute_query("SELECT COUNT(*) FROM mismatches").fetchone()[0]
        total_a = self.db.execute_query(f"SELECT COUNT(*) FROM {self.table_a}").fetchone()[0]
        total_b = self.db.execute_query(f"SELECT COUNT(*) FROM {self.table_b}").fetchone()[0]
        stats['total_a'] = total_a
        stats['total_b'] = total_b
        stats['matches'] = total_a - stats['orphans'] - stats['mismatches']
        return stats
    
    def get_side_by_side(self):
        # For mismatches, return list of dicts with a and b rows
        result = self.db.execute_query("SELECT * FROM mismatches")
        columns = [desc[0] for desc in result.description]
        rows = result.fetchall()
        return rows, columns
