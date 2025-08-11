import request

API_KEY="a2c8678628a9940ff6ce7c73c74c9565"
BASE_URL="http://api.openweathermap.org/data/2.5/weather"

city = input("Enter the city name: ")
request_url=f"{BASE_URL}?appid={API_KEY}&q={city}"
response=requests.get{requests_url}

if response.status_code==200:
    data=response.json()
    humidity=data{'main'}{'humidity'}
    pressure=data{'main'}{'pressure'}
    wind=data{'wind'}{'speed'}
    description=data{'weather'}{0}{'description'}
    temp=data{'main'}{'temp'} -273.15
    feels_like=data{'main'}{'feels_like'} -273.15
    print('Temperature', temp, '°C')
    print('Wind', wind)
    print('Pressure', pressure)
    print('Humidity', humidity)
    print('Feels like',feels_like,'°C')
    print('Description',description)
else
    print('Not good')    