# ML API with Docker Compose

Production-grade ML API with Redis caching 
and SQLite persistence, fully containerized 
using Docker Compose.

## Architecture

FastAPI (ML API) + Redis (Cache) + SQLite (Storage)
All orchestrated with Docker Compose!

## Features

- Random Forest outlet performance classifier
- Redis caching for instant repeated responses
- SQLite persistent prediction history
- Batch prediction support
- Health check monitoring
- Docker Compose orchestration

## Tech Stack

- Python, FastAPI, Scikit-learn
- Docker, Docker Compose
- Redis (caching)
- SQLite (persistence)

## Run Locally

```bash
docker-compose up --build
```

## API Endpoints

- GET  /health         - Health check
- POST /predict        - Single prediction
- POST /predict/batch  - Batch predictions
- GET  /history        - Prediction history
- GET  /metrics        - Model metrics
- DELETE /cache/{id}   - Clear cache

## Author

Bhaskar R - Senior ML Engineer