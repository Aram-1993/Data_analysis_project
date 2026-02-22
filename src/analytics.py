from sqlalchemy import create_engine
from datetime import datetime
import pandas as pd
import json
import os
import matplotlib.pyplot as plt
from pathlib import PureWindowsPath

def standard_agg(engine, group_columns, agg_type, agg_column, dim_table, 
                 fact_name='fact_ev', schema='ev_project', ascending=False):
    query_pattern = """select {group_columns}, {agg_type}({agg_column}) from {schema}.{fact_table}
                    join {schema}.{dim_table} on {dim_table}.{dim_primary_key} = {fact_table}.{fact_column}
                    group by {group_columns}
                    order by {agg_type}({agg_column}) {asc}"""
    
    # group_columns_str = ''
    # for c in group_columns:
    #     group_columns_str += c + ','
    # group_columns_str = group_columns_str[:-1]

    group_columns_str = ", ".join(group_columns)
    dim_table_name = list(dim_table.keys())[0]
    dim_primary_key = dim_table[dim_table_name]['primary_key']
    fact_column = dim_table_name + '_id'
    asc = 'asc' if ascending else 'desc'

    result_query = query_pattern.format(group_columns=group_columns_str, 
                                        agg_type=agg_type, 
                                        agg_column=agg_column,
                                        schema=schema, 
                                        fact_table=fact_name,
                                        dim_table=dim_table_name, 
                                        dim_primary_key=dim_primary_key, 
                                        fact_column=fact_column,
                                        asc=asc)
    
    return pd.read_sql(result_query, engine)
    
def generate_report(metrics_df, report_path, report_name=None, generate_graph=False, graph_top=None):
    datetime_ = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    if not report_name:
        agg_columns = metrics_df.columns
        agg_type = agg_columns[-1]
        agg_columns = "-".join(agg_columns[:-1])
        
        report_name = f"report_agg_{agg_type}_for_{agg_columns}_{datetime_}.csv"
        graph_report_name = f"report_agg_{agg_type}_for_{agg_columns}_{datetime_}.png"
    else:
        report_name = report_name + "_" + datetime_ + ".csv"
        graph_report_name = report_name + "_" + datetime_ + ".png"

    os.makedirs(report_path, exist_ok=True)
    abs_path = PureWindowsPath(report_path, report_name)
    metrics_df.to_csv(abs_path)

    if generate_graph:
        columns = metrics_df.columns

        new_column = metrics_df[columns[0]].copy()
        for c in columns[1:-1]:
            new_column += ' ' + metrics_df[c].astype('str')
        metrics_df['group_agg'] = new_column

        if graph_top:
            metrics_df = metrics_df.head(graph_top)
        
        metrics_df.plot(x='group_agg', y=columns[-1], kind='bar')
        plt.xticks(rotation=34)
        plt.title(f"{columns[-1]} for {','.join(columns[:-1])}")
        plt.xlabel(','.join(columns[:-1]))
        plt.ylabel(columns[-1])

        graph_report_path = PureWindowsPath(os.path.dirname(report_path), 'graph')
        os.makedirs(graph_report_path, exist_ok=True)

        graph_abs_path = PureWindowsPath(graph_report_path, graph_report_name)

        plt.savefig(graph_abs_path)

def daily_reports(credentials, fact_conf, report_folder_path, generate_graph_report=False, graph_top=None):
    with open(credentials, 'r') as f:
        credentials = json.load(f)
    connection_str = f'{credentials["database_type"]}://{credentials["user_name"]}:{credentials["password"]}@{credentials["host"]}:{credentials["port"]}/{credentials["database"]}'
    engine = create_engine(connection_str)

    with open(fact_conf, 'r') as f:
        configuration = json.load(f)

    group_columns = ['model', 'model_year']
    agg_column = 'range'
    dim_model_table = {'model': configuration['dim_tables']['model']}
    
    agg_type = 'max'
    model_model_year_max = standard_agg(engine, group_columns, agg_type, agg_column, dim_model_table, ascending=False)
    
    agg_type = 'min'
    model_model_year_min = standard_agg(engine, group_columns, agg_type, agg_column, dim_model_table, ascending=False)
    
    agg_type = 'avg'
    model_model_year_avg = standard_agg(engine, group_columns, agg_type, agg_column, dim_model_table, ascending=False)

    group_columns = ['make']
    dim_model_table = {'make': configuration['dim_tables']['make']}
    agg_type = 'max'
    make_max = standard_agg(engine, group_columns, agg_type, agg_column, dim_model_table, ascending=False)

    agg_type = 'min'
    make_min = standard_agg(engine, group_columns, agg_type, agg_column, dim_model_table, ascending=False)

    agg_type = 'avg'
    make_avg = standard_agg(engine, group_columns, agg_type, agg_column, dim_model_table, ascending=False)
    
    # generate_report(model_model_year_max, report_folder_path, generate_graph=True, graph_top=graph_top)
    # generate_report(model_model_year_min, report_folder_path, generate_graph=True, graph_top=graph_top)
    #generate_report(model_model_year_avg, report_folder_path, generate_graph=True, graph_top=graph_top)

    generate_report(make_max, report_folder_path, generate_graph=True, graph_top=graph_top)
    # generate_report(make_min, report_folder_path, generate_graph=True, graph_top=graph_top)
    # generate_report(make_avg, report_folder_path, generate_graph=True, graph_top=graph_top)
