import yaml

class Config:
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.csv1 = data['csv1']
        self.csv2 = data['csv2']
        self.primary_key = [col.strip() for col in data['primary_key'].split(',')]
        self.exclude_columns = [col.strip() for col in data['exclude_columns'].split(',')] if data.get('exclude_columns') else []
        self.db_path = data.get('db_path', 'comparison.db')
        
        # Performance settings
        perf = data.get('performance', {})
        self.memory_limit = perf.get('memory_limit', '4GB')
        self.threads = perf.get('threads', 4)