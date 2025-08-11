import requests

def get_weather(api_key, city):
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"} 

    try:
        response = requests.get(base_url, params=params)
        data = response.json()

        if response.status_code == 200:
            weather_description = data["weather"][0]["description"]
            temperature = data["main"]["temp"]
            print(f"Weather in {city}: {weather_description.capitalize()}")
            print(f"Temperature: {temperature}°C")
        else:
            print(f"Error: {data['message']}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    api_key = "a2c8678628a9940ff6ce7c73c74c9565" London
    city = input("Enter the city name: ")

    get_weather(api_key, city)