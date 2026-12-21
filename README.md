🌫️ FogSafe

Intelligent Winter Commute Protection

FogSafe is an intelligent winter commute protection platform designed to help commuters understand weather-related risks along their travel routes.

By combining route mapping, multi-location weather analysis and intelligent risk assessment, FogSafe helps users make more informed decisions before and during their journeys.

---

🚨 Problem Statement

Winter weather conditions such as dense fog, poor visibility, rain and adverse temperatures can make commuting difficult and potentially dangerous.

Traditional weather applications generally provide weather information for individual locations, making it difficult for commuters to understand how weather conditions may change throughout an entire journey.

💡 Our Solution

FogSafe provides route-based weather intelligence by analysing weather conditions across multiple locations along a selected journey.

It combines interactive route mapping, location-based weather information and risk analysis to provide commuters with a better understanding of potential travel hazards.

---

✨ Key Features

🗺️ 1. Interactive Route Map

- Displays the selected travel route on an interactive map.
- Provides a visual representation of the journey.
- Helps users understand the geographical route between locations.

📍 2. Multiple Location Analysis

- Analyses weather conditions across different locations along the journey.
- Provides location-specific weather information.
- Helps users understand how conditions vary throughout their route.

🌦️ 3. Weather Intelligence

- Integrates weather information through Open-Meteo.
- Provides relevant weather conditions for route analysis.
- Supports weather-based commute safety insights.

⚠️ 4. Intelligent Risk Assessment

- Evaluates weather-related risks along the selected route.
- Uses backend risk calculations.
- Helps users identify potentially challenging travel conditions.

🚗 5. Route Calculation

- Calculates routes between selected origin and destination.
- Uses OSRM routing services.
- Connects route information with weather analysis.

📊 6. Interactive Dashboard

- Presents route information and weather analysis.
- Displays location-based insights.
- Provides an accessible interface for commute planning.

---

🛠️ Technology Stack

Technology| Purpose
React| Frontend development
Tailwind CSS| UI styling
JavaScript| Frontend functionality
Python| Backend programming
FastAPI| Backend API framework
Open-Meteo| Weather information
OSRM| Route calculation
AWS Lambda| Planned serverless deployment

---

🏗️ Project Architecture

1. Users enter their origin and destination.
2. The application obtains route information.
3. The selected route is displayed on an interactive map.
4. Weather information is retrieved for relevant locations.
5. The backend processes weather and route information.
6. The risk engine evaluates potential weather-related risks.
7. FogSafe presents location-based insights and route-risk information to users.

---

☁️ AWS Integration

AWS Lambda is the planned serverless execution environment for FogSafe's backend.

The architecture is designed to support cloud deployment while maintaining the existing FastAPI application.

Cloud deployment status: Update according to the actual AWS implementation.

---

🎯 Project Objective

To improve winter commuting awareness through intelligent route mapping, multi-location weather analysis and weather-based risk assessment.

FogSafe aims to make travel planning more informed, accessible and safety-focused.

---

👩‍💻 Development

Project: FogSafe
Development: Solo hackathon project
Category: Weather Intelligence / Travel Safety

---

🎥 Demo Video

Watch FogSafe in action:

"Click here to watch the FogSafe demo" (https://youtu.be/fztJC60UNcE?si=djicZu6gc-RBIK7K)

---


Actually PROJECT Structure has been misplaced in repository so please struture it properly and it will run.
Project Structure

FogSafe/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── risk_engine.py
│   │   ├── route_service.py
│   │   ├── weather_service.py
│   │   └── security.py
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── main.jsx
│   ├── App.jsx
│   ├── App.css
│   ├── index.css
│   ├── RouteMap.jsx
│   ├── services/
│   │   ├── api.js
│   │   └── geocoding.js
│   ├── package.json
│   └── vite.config.js
│
├── README.md
└── .gitignore

Backend

Built with FastAPI and Python to handle route processing, weather data retrieval, security validation, and weather-risk calculations.

Frontend

Built with React and Vite to provide the user interface, route selection, and risk visualization.
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/d9741c18-7257-4094-87dc-bc5a84d092ca" />






📌 Project Status

Hackathon project.

The application has been developed and tested locally. Cloud deployment status should reflect the actual implementation.

---

📄 License

Developed for educational and hackathon purposes
Developed by Kamakshi Mante.
