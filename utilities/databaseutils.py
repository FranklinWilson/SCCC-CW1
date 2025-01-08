'''Utilities to support connecting to and modifying a local datababse'''

import datetime
import sqlalchemy
import typing

import utilities.requestutils as requestutils

_DEFAULT_DB_FILEPATH: str = 'test.db'

DEFAULT_ROOMS_TABLE_NAME: str = 'Rooms'
DEFAULT_APPLICATIONS_TABLE_NAME: str = 'Applications'


DEFAULT_AVAILABLE_STATE: str = 'available'
DEFAULT_PEDNING_STATE: str = 'pending'

class QueryError(Exception):
    '''Exception raised when there is a problem with a database query'''
    pass

class EntryNotFoundError(Exception):
    '''Exception raised when an entry is expected, but not found'''
    pass

def create_engine(databse_file_path: str = _DEFAULT_DB_FILEPATH):
    '''Get the connection object and metadata to a local database'''
    formatted_url: str = f'sqlite:///{databse_file_path}'
    engine = sqlalchemy.create_engine(formatted_url)
    return engine

def insert_data_to_table(engine: sqlalchemy.Engine,
                         table_name: str,
                         data: typing.List[typing.Dict[str, typing.Union[str,int]]]):
    '''Insert Specified data into the specified table with the provided connection'''
    metadata = sqlalchemy.MetaData()
    table = sqlalchemy.Table(table_name, metadata, autoload_with=engine)

    with engine.connect() as conn:
        conn.execute(sqlalchemy.insert(table), data)
        conn.commit()
    conn.close()

def get_rows_from_table(engine: sqlalchemy.Engine,
                        table_name: str) -> typing.List[dict[typing.Any, typing.Any]]:
    '''Get data in rows from the specified table'''
    metadata = sqlalchemy.MetaData()
    table = sqlalchemy.Table(table_name, metadata, autoload_with=engine)
    query = sqlalchemy.select(table)

    with engine.connect() as conn:
        result = conn.execute(query)
        rows = [dict(row._mapping) for row in result]
        return rows
    
def get_all_available_rooms(engine: sqlalchemy.Engine,
                            table_name: str = DEFAULT_ROOMS_TABLE_NAME):
    '''Get all available rooms from the database'''
    try:
        metadata = sqlalchemy.MetaData()
        table = sqlalchemy.Table(table_name, metadata, autoload_with=engine)
        query = sqlalchemy.select(
            table.columns.id,
            table.columns.name,
            table.columns.city,
            table.columns.cost
        ).where(sqlalchemy.func.lower(table.columns.state) == DEFAULT_AVAILABLE_STATE.lower())

        with engine.connect() as conn:
            result = conn.execute(query)
            rows = [dict(row._mapping) for row in result]
    except Exception as e:
        print(f'Failed to Query Database with exception: {e}')
        raise QueryError

    if rows:
        return {'rooms':rows}
    else:
        raise EntryNotFoundError
    
def get_available_rooms_in_city(engine: sqlalchemy.Engine,
                                city: str,
                                table_name: str = DEFAULT_ROOMS_TABLE_NAME):
    '''Get all available rooms from a specified city'''
    try:
        metadata = sqlalchemy.MetaData()
        table = sqlalchemy.Table(table_name, metadata, autoload_with=engine)
        query = sqlalchemy.select(
            table.columns.id,
            table.columns.name,
            table.columns.city,
            table.columns.cost
        ).where(sqlalchemy.func.lower(table.columns.state) == DEFAULT_AVAILABLE_STATE.lower(),
                sqlalchemy.func.lower(table.columns.city) == city.lower())

        with engine.connect() as conn:
            result = conn.execute(query)
            rows = [dict(row._mapping) for row in result]
    except Exception as e:
        print(f'Failed to Query Database with exception: {e}')
        raise QueryError

    if rows:
        return {'rooms':rows}
    else:
        raise EntryNotFoundError

    
def get_room_details(engine: sqlalchemy.Engine,
                     room_id: str,
                     table_name: str = DEFAULT_ROOMS_TABLE_NAME):
    '''Get the specified rooms details by ID'''
    try:
        metadata = sqlalchemy.MetaData()
        table = sqlalchemy.Table(table_name, metadata, autoload_with=engine)
        query = table.select().where(table.columns.id == room_id)

        with engine.connect() as conn:
            result = conn.execute(query)
            rows = [dict(row._mapping) for row in result]

    except Exception as e:
        print(f'Failed to Query Database with exception: {e}')
        raise QueryError

    if rows:
        return {'details':rows}
    else: 
        raise EntryNotFoundError


def apply_for_room(engine: sqlalchemy.Engine,
                   room_id: int,
                   user_email: str) -> bool:
    '''Create an application for a room'''
    data = get_all_available_rooms(engine=engine)
    for room in data['rooms']:
        if int(room['id']) == room_id:
            data = [{'userEmail': user_email, 'roomId': room_id, 'state': DEFAULT_PEDNING_STATE}]
            insert_data_to_table(engine=engine, table_name=DEFAULT_APPLICATIONS_TABLE_NAME, data=data)
            return True
    return False

def delete_application(engine: sqlalchemy.Engine,
                       id: int):
    '''Delete a room application'''
    metadata = sqlalchemy.MetaData()
    table = sqlalchemy.Table(DEFAULT_APPLICATIONS_TABLE_NAME, metadata, autoload_with=engine)
    query = table.select().where(table.columns.id == id)

    with engine.connect() as conn:
        result = conn.execute(query)
        rows = [dict(row._mapping) for row in result]
    
    if rows:
        delete_query = table.delete().where(table.columns.id == id)
        with engine.connect() as conn:
            delete_result = conn.execute(delete_query)
            conn.commit()
        
        if delete_result.rowcount > 0:
                # Delete successful
                return True
        else:
            # Delete Failed
            return False
    else:
        raise EntryNotFoundError

def cancel_application(engine: sqlalchemy.Engine,
                       id: int):
    '''Cancel a room application'''
    metadata = sqlalchemy.MetaData()
    table = sqlalchemy.Table(DEFAULT_APPLICATIONS_TABLE_NAME, metadata, autoload_with=engine)
    query = table.select().where(table.columns.id == id)

    with engine.connect() as conn:
        result = conn.execute(query)
        rows = [dict(row._mapping) for row in result]
    
    if rows:
        update_query = table.update().where(table.columns.id == id).values(state='cancelled')
        with engine.connect() as conn:
            cancel_result = conn.execute(update_query)
            conn.commit()
        
        if cancel_result.rowcount > 0:
                # Cancel successful
                return True
        else:
            # Cancel Failed
            return False
    else:
        raise EntryNotFoundError

def get_application_history(engine: sqlalchemy.Engine,
                            user_email: str):
    '''
    Get all applications associated with an email address
    '''
    try:
        metadata = sqlalchemy.MetaData()
        table = sqlalchemy.Table(DEFAULT_APPLICATIONS_TABLE_NAME, metadata, autoload_with=engine)
        query = sqlalchemy.select(
            table.columns.id,
            table.columns.userEmail,
            table.columns.roomId,
            table.columns.state
        ).where(sqlalchemy.func.lower(table.columns.userEmail) == user_email.lower())

        with engine.connect() as conn:
            result = conn.execute(query)
            rows = [dict(row._mapping) for row in result]
    except Exception as e:
        print(f'Failed to Query Database with exception: {e}')
        raise QueryError

    if rows:
        return {'applications':rows}
    else:
        raise EntryNotFoundError
    
def get_cached_weather(engine: sqlalchemy.Engine, room_id: str):
    '''
    Get the cached weather value for a room by ID, if not cached then retrieve and cache
    '''
    try:
        metadata = sqlalchemy.MetaData()
        table = sqlalchemy.Table(DEFAULT_ROOMS_TABLE_NAME, metadata, autoload_with=engine)
        query = sqlalchemy.select(
            table.columns.postcode,
            table.columns.weather,
            table.columns.lastWeatherFetch,
        ).where(sqlalchemy.func.lower(table.columns.id) == room_id)

        with engine.connect() as conn:
            result = conn.execute(query)
            weather = [dict(row._mapping) for row in result]

        now = datetime.datetime.now()

        if weather[0]['weather'] and weather[0]['lastWeatherFetch']:
            fetched_datetime = datetime.datetime.strptime(weather[0]['lastWeatherFetch'], '%m/%d/%y %H:%M:%S')
            if now - fetched_datetime < datetime.timedelta(hours=24):
                return {'weather': weather[0]['weather']}
    
        # No cached weather
        postcode = weather[0]['postcode']
        if postcode:
            lon, lat = requestutils.convert_postcode_to_coordinates(postcode=postcode)
            weather = requestutils.get_todays_weather_details(lattitide=lat, longitude=lon)

        with engine.connect() as conn:
            conn.execute(sqlalchemy.update(table).where(
                sqlalchemy.func.lower(table.columns.id) == room_id).values(
                    weather = weather, lastWeatherFetch = now.strftime(format='%m/%d/%y %H:%M:%S')))
            conn.commit()
        
        return {'weather': weather}

    except Exception as e:
        print(f'Failed to Query Database with exception: {e}')
        raise QueryError

def get_room_postcode(engine: sqlalchemy.Engine, room_id: str):
    '''
    Get a rooms postcode by room_id
    '''
    try:
        metadata = sqlalchemy.MetaData()
        table = sqlalchemy.Table(DEFAULT_ROOMS_TABLE_NAME, metadata, autoload_with=engine)
        query = sqlalchemy.select(
            table.columns.postcode,
        ).where(sqlalchemy.func.lower(table.columns.id) == room_id)

        with engine.connect() as conn:
            result = conn.execute(query)
            postcode = [dict(row._mapping) for row in result]

        if postcode[0]['postcode']:
            return postcode[0]['postcode']
        else:
            raise EntryNotFoundError
        
    except Exception as e:
        print(f'Failed to Query Database with exception: {e}')
        raise QueryError(e)

def main():
    engine = create_engine()
    get_cached_weather(engine=engine, room_id='1')

if __name__ == '__main__':
    main()

