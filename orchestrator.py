'''
API Orchestrator
'''
import fastapi
import json

import utilities.databaseutils as databaseutils
import utilities.requestutils as requestutils


app = fastapi.FastAPI()

@app.get("/")
async def root_endpoint():
    '''Root endpoint for testing purposes'''
    return {"message": "Orchestrator Root Endpoint"}


@app.get('/distance')
async def get_distance(origin_lat: float, origin_long: float, dest_lat: float, dest_lon: float):
    '''End point to get the distance by road between two co-ordinates'''
    distance = requestutils.get_route_distance(start_coord=(origin_lat, origin_long), end_coords=(dest_lat, dest_lon))
    response = {'distance': distance}
    return response

@app.get('/weather')
async def get_wether(lat: float, lon: float):
    '''End point to get the current weather at the specified location'''
    weather = requestutils.get_todays_weather_details(lattitide=lat, longitude=lon)
    response = {'weather': weather}
    return response

@app.get('/rooms')
async def get_rooms():
    '''End point to get all available rooms'''
    engine = databaseutils.create_engine()
    data = databaseutils.get_available_rooms(engine=engine)
    return json.dumps(data)

@app.get('/apply')
async def apply_for_room(room_id: str,
                         user_email: str):
    '''End point to apply for a room'''
    engine = databaseutils.create_engine()
    result = databaseutils.apply_for_room(engine=engine, room_id=room_id, user_email=user_email)
    return {'result': result}

@app.get('cancel')
async def cancel_room_application(room_id: str,
                                  user_email: str):
    '''End point to cancel a users room application'''

@app.get('history')
async def get_application_hisotry(user_email: str):
    '''End point to view a users application history'''