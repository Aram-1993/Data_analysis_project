from sqlalchemy import create_engine
import pandas as pd
from datetime import datetime


def dim_table(dataframe: pd.DataFrame, columns_map: dict, sql_alch_engine: create_engine, table_name: str, schema_name='ev_project'):
    columns_n = list(columns_map.keys())
    dim_df = dataframe[columns_n]
    dim_df = dim_df.dropna(how='all')
    dim_df = dim_df.drop_duplicates()
    dim_df = dim_df.sort_values(columns_n)
    dim_df = dim_df.rename(columns=columns_map)
    dim_df = dim_df.fillna('')
    dim_df.to_sql(table_name, sql_alch_engine, schema=schema_name, index=False, if_exists='append')

def fact_table(configuration, df, engine, schema_name='ev_project'):
    final_columns = [*configuration['fact_table']['table_columns'].values()]

    for d_t in configuration['dim_tables'].keys():
        query = f'select * from {schema_name}.{d_t}'
        new_id_name = f'{d_t}_id'
        dim = pd.read_sql(query, engine).rename(columns={configuration['dim_tables'][d_t]['primary_key']: new_id_name})

        for c in configuration['dim_tables'][d_t]['join_keys'][1]:
            df[c] = df[c].fillna("")

        df = df.merge(dim, how='inner', left_on=configuration['dim_tables'][d_t]['join_keys'][1], 
                             right_on=configuration['dim_tables'][d_t]['join_keys'][0])
        final_columns.append(new_id_name)

    df = df.rename(columns=configuration['fact_table']['table_columns'])
    
    df = df[final_columns]
    df.to_sql(configuration['fact_table']['table_name'], engine, index=False, if_exists="append", schema=schema_name)

def map_table(configuration, df, engine, schema_name='ev_project'):
    columns_dict = configuration["make_model_map"]["table_columns"]
    df = df[[columns_dict["make"]["join_keys"][1][0], columns_dict["model"]["join_keys"][1][0]]].drop_duplicates()
    final_columns = [c +"_id" for c in columns_dict.keys()]

    for d_t in columns_dict.keys():
        query = f'select * from {schema_name}.{d_t}'
        new_id_name = f'{d_t}_id'
        dim = pd.read_sql(query, engine).rename(columns={columns_dict[d_t]['primary_key']: new_id_name})

        for c in columns_dict[d_t]['join_keys'][1]:
            df[c] = df[c].fillna("")

        df = df.merge(dim, how='inner', left_on=columns_dict[d_t]['join_keys'][1], 
                             right_on=columns_dict[d_t]['join_keys'][0])
    
    df = df[final_columns]
    df.to_sql(configuration['make_model_map']['table_name'], engine, index=False, if_exists="append", schema=schema_name)

