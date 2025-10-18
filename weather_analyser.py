import csv
import requests
import statistics
import matplotlib.pyplot as plt


class analyser:
    def __init__(self):
        self.data =[]
        self.headers = []

    def fetch_weather_data(self, city, api_key):
        url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric"
        response = requests.get(url)
        if response.status_code == 200:
            print ("Success!")
            data = response.json()

            # Set up headers
            self.headers = ['date', 'temperature', 'humidity', 'rainfall', 'windspeed']
            self.data=[]

            # Loop through the forecast list
            for item in data['list']:
                row = {
                    'date': item['dt_txt'],
                    'temperature': item['main']['temp'],
                    'humidity': item['main']['humidity'],
                    'rainfall': item.get('rain', {}).get('3h', 0.0),
                    'wind_speed': item['wind']['speed']
                }
                self.data.append(row)
            print(f"Fetched {len(self.data)} weather records")

        else:
            print("Failed")


    def get_nummeric_values (self, column_name):
        values = []
        for row in self.data:
            try:
                value = float(row[column_name])
                values.append(value)
            except(KeyError, ValueError):
                continue
        return values
    
    def clean_data(self):
        unique = []
        for row in self.data:
            if row['date'] not in [item['date'] for item in unique ]:
                unique.append(row)

        self.temp_values = self.get_nummeric_values('temperature')
        self.mean_values = statistics.mean(self.temp_values)
        std_values = statistics.stdev(self.temp_values)

        outliers_count = 0
        for row in unique:
            if abs(row['temperature']-self.mean_values) > 2 * std_values:
                outliers_count += 1
        print(f"Outliers found {outliers_count}")
            
        duplicates_removed = len(self.data)- len(unique)
        self.data = unique
        print(f"Duplicates removed {duplicates_removed}")

    def analyse_trends (self):
        min_values = min(self.temp_values)
        max_values = max(self.temp_values)

        self.rainfall_values = self.get_nummeric_values('rainfall')
        total_rainfall = sum(self.rainfall_values)
        avg_rainfall = statistics.mean(self.rainfall_values)
        rainy_days = sum(1 for r in self.rainfall_values if r > 0)
        print(f"Rainty Days : {rainy_days}")

        mid = len(self.temp_values) // 2
        first_half_avg = statistics.mean(self.temp_values[:mid])
        second_half_avg = statistics.mean(self.temp_values[mid:])
        if second_half_avg > first_half_avg:
            trend = "Increasing"
        else:
            trend = "Decreasing"

        print(f"Trend : {trend}")
    
    def visualise_parameters(self, variable):
        dates =[]
        for row in self.data:
            dates.append(row['date']) # Fill up the dates from item date in the data
        x_values = dates
        if variable == 'rainfall':
            y_values = self.rainfall_values
        elif variable == 'temperature':
            y_values = self.temp_values
        plt.bar(x_values, y_values)
        plt.title('rainfall Over Time')
        plt.xlabel('Date')
        plt.ylabel('Rainfall (°C)')
        plt.xticks(rotation=45)  # Rotate date labels so they don't overlap
        plt.tight_layout()  # Adjust layout to prevent label cutoff
        plt.savefig('temperature_chart.png')
        plt.show()

    def forecast_temperature(self,window_size):
        values = self.temp_values[-window_size:]
        mean = statistics.mean(values)
        print( f"Forecast temperature {mean}")




analyser = analyser()

analyser.fetch_weather_data('ahmedabad','7e9925c08c2293c1a0ec16bafc998765')
analyser.clean_data()
analyser.analyse_trends()
analyser.forecast_temperature(5) 

    