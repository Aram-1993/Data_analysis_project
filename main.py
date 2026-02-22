from src.data_processing_pipeline import get_configs, main_pipeline
from src.analytics import daily_reports


ABS_PATH_CONF = "/Users/Acer/OneDrive/Bureaublad/project_ev/config"
ABS_PATH_REPORT = "/Users/Acer/OneDrive/Bureaublad/project_ev/report"
ABS_PATH_GRAPH = "/Users/Acer/OneDrive/Bureaublad/project_ev/graph_report"


if __name__ == '__main__':
    credentials, fact_config = get_configs(ABS_PATH_CONF)

    main_pipeline("DelTa", credentials, fact_config)

    daily_reports(credentials, fact_config, ABS_PATH_REPORT, generate_graph_report=True, graph_top=10)