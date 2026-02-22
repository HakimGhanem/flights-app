# Flights by Country

## Overview
This project allows users to explore flight arrivals for six major airports (DXB, LHR, CDG, SIN, HKG, AMS) and ask natural language questions about today's flights. Data is fetched from [FlightAPI.io](https://www.flightapi.io/) and interpreted using an LLM.

---

## Architecture

- **Frontend:** Streamlit app (`app.py`) with two tabs: Q&A interface and Heatmap Analysis.
- **Backend:** FastAPI app (`backend/main.py`) serving endpoints for flight data, LLM query handling, and heatmap data.
- **Flight API Client:** `flights/api_client.py` - async HTTP client with parsing of API responses, supports single day and historical data fetching.
- **LLM Adapter:** `flights/llm_adapter.py` - wrapper for querying the LLM and generating answers.
- **Data Explorer:** `flights/explorer.py` - processes API data into Pandas DataFrame and provides utility functions.
- **Heatmap Visualization:** `flights/heatmap_viz.py` - creates Seaborn heatmaps for flight distribution analysis (inspired by [flights-Heatmap-Seaborn](https://github.com/tushar-1920/flights-Heatmap-Seaborn)).
- **Tests:** `tests/test_api_client.py`, `tests/test_explorer.py`.
- **Environment Variables:** `.env` (API keys, LLM settings).

---

## LLM Integration Architecture

The system consists of three main layers:

1. **Frontend (Streamlit)** – provides the user interface where a person can enter flight-related questions and see the results.  
2. **Backend (FastAPI)** – receives queries from the frontend, handles communication with the FlightAPI, performs preprocessing, and integrates with the LLM for reasoning.  
3. **External APIs (FlightAPI.io)** – provide real-time flight schedule data, which is then enriched and structured before being passed to the LLM.  

---

## Query Flow

1. The user types a question in the Streamlit interface (e.g., "Which country has the most arrivals to DXB today?").  
2. The query, along with parameters such as IATA code and day, is sent to the FastAPI backend.  
3. The backend makes a secure request to the FlightAPI using the API key stored in the `.env` file.  
4. The flight schedule data is fetched, cleaned, and transformed into a structured format.  
5. The backend calls the LLM with this structured data to generate a natural-language answer.  
6. The response is returned to the frontend and displayed to the user.  

---

## Why This Approach?

- **Separation of Concerns** – frontend handles UI only, backend handles logic and LLM integration.  
- **Security** – API keys are never exposed to the user or frontend.  
- **Preprocessing** – flight data can be normalized and validated before passing to the LLM, improving reliability.  
- **Scalability** – backend can be containerized with Docker and deployed on Render.com, making it easy to scale independently from the UI.  
- **Flexibility** – this architecture allows adding new data sources or swapping the LLM provider without changing the frontend.

---

## Setup Instructions

### Prerequisites

- Python 3.12+ (or Python 3.10+)
- pip
- Docker and Docker Compose (optional, for containerized deployment)

### Local Development Setup

1. **Clone the repository** (if not already done)

2. **Create a `.env` file** in the root directory with the following variables:
   ```env
   FLIGHTAPI_KEY=your_flightapi_key_here
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   BACKEND_URL=http://localhost:8000
   ```
   
   You can get:
   - `FLIGHTAPI_KEY` from [FlightAPI.io](https://www.flightapi.io/)
   - `OPENROUTER_API_KEY` from [OpenRouter.ai](https://openrouter.ai/)

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the backend** (in one terminal):
   ```bash
   uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
   ```

5. **Run the frontend** (in another terminal):
   ```bash
   streamlit run app.py
   ```

6. **Access the application**:
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000
   - Health check: http://localhost:8000/health
   - API docs: http://localhost:8000/docs

### Features

#### 📊 Q&A Tab
- Ask natural language questions about flight data
- Select from 6 major airports (DXB, LHR, CDG, SIN, HKG, AMS)
- Get AI-powered answers using LLM

#### 🔥 Heatmap Analysis Tab
- **Flight Distribution by Day & Hour**: Visualize when flights arrive throughout the week/month
- **Flight Distribution by Country & Day**: See which countries have the most flights on each day
- **Flight Distribution by Airline & Day**: Analyze airline activity patterns
- **Focus on CDG Airport**: Specialized analysis for Charles de Gaulle Airport
- **Week/Month View**: Toggle between 7-day and 30-day analysis periods
- Inspired by [flights-Heatmap-Seaborn](https://github.com/tushar-1920/flights-Heatmap-Seaborn) project

### Docker Setup

1. **Create a `.env` file** (same as above)

2. **Build and run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

3. **Access the application**:
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000

### Troubleshooting

- **Backend not responding**: Make sure the backend is running on port 8000 and check the `.env` file has the correct `BACKEND_URL`
- **API errors**: Verify your `FLIGHTAPI_KEY` and `OPENROUTER_API_KEY` are valid
- **Import errors**: Make sure all dependencies are installed with `pip install -r requirements.txt`  