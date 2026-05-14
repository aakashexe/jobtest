import argparse
import os
from config import Config
from db_manager import DBManager
from comparator import Comparator
import matplotlib.pyplot as plt

def main():
    parser = argparse.ArgumentParser(description="Compare two CSV files")
    parser.add_argument('--config', required=True, help='Path to config YAML file')
    args = parser.parse_args()
    
    config = Config(args.config)
    
    db = DBManager(config.db_path, config.memory_limit, config.threads)
    
    comparator = Comparator(db, config.primary_key, config.exclude_columns)
    
    comparator.prepare_tables(config.csv1, config.csv2)
    comparator.find_differences()
    
    stats = comparator.get_stats()
    print("Comparison Stats:")
    for k, v in stats.items():
        print(f"{k}: {v}")
    
    # Export results to CSV
    db.execute_query("COPY orphans TO 'orphans.csv' (HEADER)")
    db.execute_query("COPY additions TO 'additions.csv' (HEADER)")
    db.execute_query("COPY mismatches TO 'mismatches.csv' (HEADER)")
    
    # Side-by-side for mismatches
    rows, columns = comparator.get_side_by_side()
    with open('mismatches_side_by_side.csv', 'w') as f:
        f.write(','.join(columns) + '\n')
        for row in rows:
            f.write(','.join(str(x) for x in row) + '\n')
    
    # Generate graphs
    generate_graphs(stats)
    
    db.close()

def generate_graphs(stats):
    # Bar chart for difference types
    labels = ['Orphans', 'Additions', 'Mismatches']
    values = [stats['orphans'], stats['additions'], stats['mismatches']]
    plt.figure(figsize=(8, 6))
    plt.bar(labels, values, color=['red', 'green', 'blue'])
    plt.title('Difference Types')
    plt.ylabel('Count')
    plt.savefig('differences_bar.png')
    plt.close()
    
    # Pie chart for match rate
    matches = stats['matches']
    total = stats['total_a']
    plt.figure(figsize=(8, 6))
    plt.pie([matches, total - matches], labels=['Matches', 'Differences'], autopct='%1.1f%%')
    plt.title('Match Rate')
    plt.savefig('match_rate_pie.png')
    plt.close()

if __name__ == '__main__':
    main()
