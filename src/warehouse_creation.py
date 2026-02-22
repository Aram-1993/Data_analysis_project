from sqlalchemy import MetaData, Table, Column, String, Integer, ForeignKey, Float, TIMESTAMP
from sqlalchemy.sql import func
import pandas as pd


def create_warehouse(connection):

    metadata = MetaData()

    Table('make', metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('make', String),
            schema='ev_project')
    Table('model', metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('model', String),
            schema='ev_project')

    Table('ev_type', metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('ev_type', String),
            schema='ev_project')

    Table('e_utility', metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('e_utility', String),
            schema='ev_project')

    Table('location', metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('county', String),
            Column('city', String),
            Column('state', String),
            schema='ev_project')

    Table('make_model_map', metadata,
            Column('model_id', Integer, ForeignKey('ev_project.model.id')),
            Column('make_id', Integer, ForeignKey('ev_project.make.id')),
            schema='ev_project')

    Table('fact_ev', metadata,
            Column('id', Integer, autoincrement=True, primary_key=True),
            Column('make_id', Integer, ForeignKey('ev_project.make.id')),
            Column('model_id', Integer, ForeignKey('ev_project.model.id')),
            Column('model_year', Integer),
            Column('range', Float),
            Column('ev_type_id', Integer, ForeignKey('ev_project.ev_type.id')),
            Column('location_id', Integer, ForeignKey('ev_project.location.id')),
            Column('e_utility_id', Integer, ForeignKey('ev_project.e_utility.id')),
            Column('event_local_timestamp', TIMESTAMP, server_default=func.now()),
            schema='ev_project')

    metadata.create_all(connection)


if __name__ == '__main__':
        print("VIGEEEEEEEN")