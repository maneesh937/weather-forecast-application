# Weather Forecast Application

## Project Overview
The Weather Forecast Application is a web-based application developed using Python and Django. It allows users to search for weather information across different cities, view forecasts, compare weather conditions, and manage their favorite cities.

## Technologies Used
- **Frontend:** HTML, CSS, JavaScript, Bootstrap
- **Backend:** Python, Django
- **Database:** MySQL
- **API:** OpenWeather API
- **Development Tool:** Visual Studio Code

## Features
1. User registration, login and logout.
2. Current weather information for searched cities.
3. Five-day weather forecast.
4. Additional weather details, including pressure, visibility, wind and sunrise/sunset.
5. Celsius, Fahrenheit and Kelvin temperature conversion.
6. Weather recommendations based on weather conditions.
7. Rule-based weather alerts.
8. Favorite city management.
9. Weather comparison between two cities.
10. Recent weather searches.
11. Search history with individual and bulk deletion.
12. Dashboard with weather search statistics.
13. Responsive interface using Bootstrap.

## Project Structure
```text
weather_project/
│
├── config/
│   ├── settings.py
│   └── urls.py
│
├── weather/
│   ├── migrations/
│   ├── templates/weather/
│   ├── static/weather/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
│
├── manage.py
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository
```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd weather_project
```

### 2. Create a virtual environment
```bash
python -m venv venv
```

### 3. Activate the environment (Windows)
```powershell
venv\Scripts\activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure environment variables
Create a `.env` file in the project root and configure your database credentials and OpenWeather API key.

Do not upload passwords or API keys to GitHub.

### 6. Configure MySQL
Create the MySQL database and configure the database connection in Django settings.

### 7. Apply migrations
```bash
python manage.py migrate
```

### 8. Run the development server
```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## API
This project uses the OpenWeather API to retrieve current weather information and forecast data.

Website: https://openweathermap.org/api

## Future Enhancements
- Weather notifications.
- Improved location-based weather search.
- Interactive weather visualizations.
- Cloud deployment.
- Integration with official severe-weather alert sources.

## Author
B.Tech – Computer Science and Engineering  
Specialization: Data Science and Big Data Analytics

## Project Status
Core application features implemented. Final testing and deployment preparation in progress.