'''Utilities to support connecting to and modifying a local datababse'''

import sqlalchemy
import typing

_DEFAULT_DB_FILEPATH: str = 'test.db'

def create_engine(databse_file_path: str = _DEFAULT_DB_FILEPATH):
    '''Get the connection object and metadata to a local database'''
    formatted_url: str = f'sqlite:///{databse_file_path}'
    engine = sqlalchemy.create_engine(formatted_url)
    return engine

def insert_data_to_table(connection: sqlalchemy.Connection,
                         table_name: str,
                         data: typing.List[typing.Dict[str, typing.Union[str,int]]]):
    '''Insert Specified data into the specified table with the provided connection'''
    engine:sqlalchemy.Engine = create_engine()
    connection = engine.connect()
    metadata = sqlalchemy.MetaData()
    table = sqlalchemy.Table(table_name, metadata, autoload_with=engine)

    result = connection.execute(table.select())
    rows = [dict(row) for row in result]

def main():
    print('Hello World')


if __name__ == '__main__':
    main()

