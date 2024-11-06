'''
API Orchestrator
'''
import fastapi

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
