# Elasticsearch API Backend 🚀

A modern backend application built with **FastAPI** as the client layer and **Elasticsearch** as the search engine brain.

## 🔥 Overview
This project is an evolving search engine implementation. It exposes a clean REST API that allows users to seamlessly insert datasets, query text, and run CRUD operations natively mapped down to an Elasticsearch cluster. 

It is designed with scale and learning in mind—starting with basic CRUD concepts and scaling upwards into Typo Tolerances, N-Grams mapping, and Semantic Vector searching.

## 🧱 Project Ecosystem
* **FastAPI**: Handling API requests natively and quickly.
* **Elasticsearch (v8.11.0)**: Our data store and search layer.
* **Docker Compose**: Used to spin up the local Elasticsearch single-node cluster seamlessly.

---

## 🏃 Getting Started

### 1. Fire up the Database
Make sure Docker is running on your machine, then run the docker-compose file included at the root of the project to spin up Elasticsearch.
```bash
docker-compose up -d
```
*(The local database will be accessible at http://localhost:9200)*

### 2. Setup Python Environment
Activate your virtual environment and install dependencies:
```bash
..\venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the API App
From the `elasticsearch-project` directory, launch the `uvicorn` live server:
```bash
uvicorn app.main:app --reload
```

---

## 🌐 Available Endpoints

You can view the fully interactive Swagger UI by visiting **http://127.0.0.1:8000/docs**.

### Administrative Tools
- **`POST /admin/upload`** - Scans the `data/products.csv` file and natively runs a high-speed `helpers.bulk()` payload into Elasticsearch to seed the database.

### Search & Product Operations
- **`GET /search?q={keyword}`** - Searches the database for matching products using standard keyword matching. 
- **`POST /products`** - Insert an individual product into the search index.
- **`GET /products/{id}`** - Retrieve a single product by its Elasticsearch ID.
- **`PUT /products/{id}`** - Update a specific product by its ID.
- **`DELETE /products/{id}`** - Delete a specific product by its ID.

---

## 🗺️ Roadmap
The architecture roadmap can be viewed in `roadmap.md`—spanning versions from V1 (Basic API Hooks) through to V12 (Type-ahead aggregations and Semantic AI search capabilities).
