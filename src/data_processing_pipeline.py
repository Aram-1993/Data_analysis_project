from src.warehouse_creation import create_warehouse
from src.data_processing import dim_table, fact_table, map_table
from sqlalchemy import create_engine, text
import pandas as pd
from datetime import datetime
import json
import os


def get_configs(config_path) -> tuple:
    files = os.listdir(config_path)
    credentials = None
    fact_conf = None
    for f in files:
        if f.endswith('.json'):
            if f.lower() == 'credentials.json':
                credentials = f
            elif f.lower() == 'fact_config.json':
                fact_conf = f
        if credentials and fact_conf:
            return os.path.join(config_path, credentials), os.path.join(config_path, fact_conf)

def main_pipeline(load_type, credentials_path, fact_path):
    load_type = load_type.lower()

    with open(credentials_path, 'r') as f:
        credentials = json.load(f)
    connection_str = f'{credentials["database_type"]}://{credentials["user_name"]}:{credentials["password"]}@{credentials["host"]}:{credentials["port"]}/{credentials["database"]}'
    
    engine = create_engine(connection_str)
    with open(fact_path, 'r') as f:
        configuration = json.load(f)

    data_dir = configuration["data_dir"]
    expected_schema = configuration["expected_schema"]

    c_make = {'Make': 'make'}
    c_model = {'Model': 'model'}
    c_type = {'Electric Vehicle Type': 'ev_type'}
    c_utility = {'Electric Utility': 'e_utility'}
    c_location = {'County': 'county', 'City': 'city', 'State': 'state'}

    if load_type == 'full':
        table_existance_q = "select table_name from information_schema.tables " \
                                "where table_schema  = 'ev_project'"
        meta_data = pd.read_sql(table_existance_q, engine)
        meta_data = meta_data['table_name'].to_list()

        fact_tbn = [configuration['fact_table']['table_name']]
        dim_tables = list(configuration['dim_tables'].keys())
        map_table_ = [configuration["make_model_map"]["table_name"]]
        inspect_tables = map_table_ + fact_tbn + dim_tables 
        
        for r in inspect_tables:
            if r in meta_data:
                with engine.connect() as connection:
                    connection.execute(text(f"DROP TABLE ev_project.{r};"))
                    connection.commit()

        create_warehouse(engine)

        dir_elements = os.listdir(data_dir)

        is_first_file = True
        for f in dir_elements:
            abs_path = os.path.join(data_dir, f)

            if f.endswith('.csv'):
                df = pd.read_csv(abs_path)
                df_columns = df.columns
                for c in expected_schema:
                    if c not in df_columns:
                        break

                else:
                    if is_first_file:
                        dim_table(df, c_make, engine, 'make')
                        dim_table(df, c_model, engine, 'model')
                        dim_table(df, c_type, engine, 'ev_type')
                        dim_table(df, c_utility, engine, 'e_utility')
                        dim_table(df, c_location, engine, 'location')

                        map_table(configuration, df, engine)
                        is_first_file = False

                    fact_table(configuration, df, engine)

                    # files processed
                    file_name = os.path.basename(abs_path)
                    file_dir = os.path.dirname(abs_path)

                    file_list = file_name.split('.')
                    if file_list[0].find('proceeded_ev_project') != -1:
                        file_list[0] = file_list[0][:-40]
                    
                    time_now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                
                    new_file_name  = f"{file_list[0]}_{time_now}_proceeded_ev_project.{file_list[1]}"
                
                    new_file_path = os.path.join(file_dir, new_file_name)
                    
                    os.rename(abs_path, new_file_path)

    # Delta load
    elif load_type == 'delta':
        data_dir = configuration["data_dir"]
        expected_schema = configuration["expected_schema"]

        files_to_process = []
        dir_elements = os.listdir(data_dir)
        for f in dir_elements:
            if f.endswith('.csv') and not f.endswith("proceeded_ev_project.csv"):
                abs_path = os.path.join(data_dir, f)
                df = pd.read_csv(abs_path)
                df_columns = df.columns
                for c in expected_schema:
                    if c not in df_columns:
                        break
                else:
                    files_to_process.append(abs_path)
                    fact_table(configuration, df, engine)

                    # files processed
                    file_name = os.path.basename(abs_path)
                    file_dir = os.path.dirname(abs_path)

                    file_list = file_name.split('.')
                    time_now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                
                    new_file_name  = f"{file_list[0]}_{time_now}_proceeded_ev_project.{file_list[1]}"
                
                    new_file_path = os.path.join(file_dir, new_file_name)
                    
                    os.rename(abs_path, new_file_path)
    else:
        print(f"Unknown load type {load_type} please use full or delta")
