'''
API request utils
'''
import json
import requests
import typing

_SUCCESSFUL_STATUS_CODE: int = 200

_DEFAULT_OSRM_ROUTE_URL: str = 'http://router.project-osrm.org/route/v1/driving/'
_DEFAULT_WEATHER_URL: str = 'http://www.7timer.info/bin/api.pl'
_DEFAULT_OSRM_ROUTE_PARAMS: typing.Dict[str, str] = {'overview': 'false','steps': 'false'}
_DEFAULT_WEATHER_PARAMS: typing.Dict[str, str] = {'product': 'civillight', 'output': 'json'}


class ResponseError(Exception):
    '''Exception raised when API request receives a non 200 response code'''
    pass


def get_request_data_json(end_point: str,
                          params: typing.Dict[str, str]):
    '''Make a HTTP request, handle response status, and return retrieved data'''
    response = requests.get(end_point, params=params)
    response_status = response.status_code

    if response_status == _SUCCESSFUL_STATUS_CODE:
        data = response.json() # Deserialise
        return data
    else:
        raise ResponseError(f'Received Status Code: {response_status}')


def get_route_distance(start_coord: tuple[float, float],
                       end_coords: tuple[float, float]):
    '''
    Get the distance between two co-ordinates
    https://project-osrm.org/docs/v5.24.0/api/?language=cURL#route-service
    '''
    # Format OSRM route endpoint
    end_point: str = f'{_DEFAULT_OSRM_ROUTE_URL}{start_coord[1]},{start_coord[1]};{end_coords[1]},{end_coords[0]}'

    data = get_request_data_json(end_point=end_point,params=_DEFAULT_OSRM_ROUTE_PARAMS)
    distance = data['routes'][0]['distance'] # This doesn't seem correct??? Is this in m?

    return distance


def get_todays_weather_details(lattitide: float,
                               longitude: float):
    '''
    Get the weather details from the specified location
    https://www.7timer.info/doc.php#api
    '''
    location_params: typing.Dict[str, str] = {'lat':str(lattitide),'lon': str(longitude)}
    request_params: typing.Dict[str, str] = location_params | _DEFAULT_WEATHER_PARAMS

    data = get_request_data_json(end_point=_DEFAULT_WEATHER_URL, params=request_params)
    weather_type: str = data['dataseries'][0]['weather']

    return weather_type


def main():
    # Test Data
    nottingham_coords: tuple[float, float] = (52.9540, 1.1550)
    bristol_coords: tuple[float, float] = (51.4545, 2.5879)

    # Test distance request
    route_info = get_route_distance(bristol_coords, nottingham_coords)
    print(route_info)

    # Test weather request
    weather: str = get_todays_weather_details(lattitide=nottingham_coords[0], longitude=nottingham_coords[1])
    print(weather)


if __name__ == '__main__':
    main()