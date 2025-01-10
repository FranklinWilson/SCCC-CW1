'''
API Orchestrator
'''
import fastapi
import fastapi.middleware
import fastapi.middleware.cors
import pydantic

import utilities.databaseutils as databaseutils
import utilities.requestutils as requestutils


app = fastapi.FastAPI()

app.add_middleware(
    fastapi.middleware.cors.CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)

class ResponseModel(pydantic.BaseModel):
    success: bool
    message: str
    data: dict = {}

@app.get("/")
async def root_endpoint():
    '''Root endpoint for testing purposes'''
    return ResponseModel(success=True, message="Orchestrator Root Endpoint", data={})


@app.get('/distance')
async def get_distance(origin_lat: float, origin_long: float, dest_lat: float, dest_lon: float):
    '''End point to get the driving travel time by road between two co-ordinates'''
    distance = requestutils.get_route_time(start_coord=(origin_lat, origin_long), end_coords=(dest_lat, dest_lon))
    response = {'distance': distance}
    return response


@app.get('/distance-postcode')
async def get_distance_between_postcodes(first_postcode: str, second_postcode: str):
    '''End point to get the distance by road between two postcodes'''
    distance = requestutils.get_route_time_between_postcodes(first_postcode=first_postcode, second_postcode=second_postcode)
    data = {'distance': distance}
    return ResponseModel(success=True, message="Retrieved Distance", data=data)


@app.get('/weather-coordinates')
async def get_weather_coordinates(lat: float, lon: float):
    '''End point to get the current weather at the specified location with co-ordinates'''
    weather = requestutils.get_todays_weather_details(lattitide=lat, longitude=lon)
    response = {'weather': weather}
    return ResponseModel(success=True, message='Retrieved weather', data=response)


@app.get('/weather-postcode')
async def get_weather_postcode(postcode: str):
    '''End point to get the current weather at the specified location with postcode'''
    try:
        lon, lat = requestutils.convert_postcode_to_coordinates(postcode=postcode)
    except requestutils.ResponseError:
        return ResponseModel(success=False, message='Request Failed, bad postcode')
    
    weather = requestutils.get_todays_weather_details(lattitide=lat, longitude=lon)
    response = {'weather': weather}
    return ResponseModel(success=True, message='Retrieved weather', data=response)


@app.get('/weather-room-id')
async def get_weather_by_room_id(room_id: str):
    '''End point to get the current weather at a room's location'''
    engine = databaseutils.create_engine()
    data = databaseutils.get_cached_weather(engine=engine, room_id=room_id)
    return ResponseModel(success=True, message='Retrieved weather', data=data)


@app.get('/rooms')
async def get_all_rooms():
    '''End point to get all available rooms'''
    engine = databaseutils.create_engine()
    try:
        data = databaseutils.get_all_available_rooms(engine=engine)
        return ResponseModel(success=True, message='Collected Rooms', data=data)
    except databaseutils.EntryNotFoundError:
        return ResponseModel(success=True, message='No entries found', data={})


@app.get('/rooms-in-city')
async def get_rooms_in_city(city: str):
    '''End point to get all available rooms in the specified city'''
    engine = databaseutils.create_engine()
    try:
        data = databaseutils.get_available_rooms_in_city(engine=engine, city=city)
        return ResponseModel(success=True, message='Collected Rooms', data=data)
    except databaseutils.EntryNotFoundError:
        return ResponseModel(success=True, message='No entries found', data={})


@app.get('/details')
async def get_details(room_id: str):
    '''End point to get a room's details'''
    engine = databaseutils.create_engine()
    try:
        data = databaseutils.get_room_details(engine=engine, room_id=room_id)
        return ResponseModel(success=True, message='Collected Details', data=data)
    except databaseutils.EntryNotFoundError:
        return ResponseModel(success=True, message='Entry not found', data={})


@app.post('/apply')
async def apply_for_room(room_id: int,
                         user_email: str):
    '''End point to apply for a room'''
    engine = databaseutils.create_engine()
    result = databaseutils.apply_for_room(engine=engine, room_id=room_id, user_email=user_email)
    return {'result': result}


@app.post('/delete')
async def delete_room_application(id: str):
    '''End point to delete a users room application'''
    engine = databaseutils.create_engine()
    result = databaseutils.delete_application(engine=engine, id=id)
    try:
        if result:
            return ResponseModel(success=True, message='Deleted Application')
        else:
            return ResponseModel(success=False, message='Failed to Delete Application')
    except databaseutils.EntryNotFoundError:
        return ResponseModel(success=True, message='Application already removed')


@app.post('/cancel')
async def cancel_room_application(id: str):
    '''End point to cancel a users room application'''
    engine = databaseutils.create_engine()
    result = databaseutils.cancel_application(engine=engine, id=id)
    try:
        if result:
            return ResponseModel(success=True, message='Cancelled Application')
        else:
            return ResponseModel(success=False, message='Failed to Cancel Application')
    except databaseutils.EntryNotFoundError:
        return ResponseModel(success=False, message='Application doesn\'t exist')


@app.get('/history')
async def get_application_history(user_email: str):
    '''End point to view a users application history'''
    engine = databaseutils.create_engine()
    try:
        data = databaseutils.get_application_history(engine=engine, user_email=user_email)
        return ResponseModel(success=True, message='Applications Found', data=data)
    except databaseutils.EntryNotFoundError:
        return ResponseModel(success=False, message='Did not find any applications')


@app.get('/postcode-to-coordinates')
async def get_postcode_coordinates(postcode: str):
    '''End point to convert the provided postcode to co-ordinates'''
    try:
        lon, lat = requestutils.convert_postcode_to_coordinates(postcode=postcode)
    except requestutils.ResponseError:
        return ResponseModel(success=False, message='Request Failed, bad args?')
    
    response = {'lon': lon,'lat': lat}
    return ResponseModel(success=True, message='Retrieved Co-ordinates', data=response)
