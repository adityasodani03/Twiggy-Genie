# 🍔 Twiggy Genie

**An AI-powered food discovery and ordering platform**

Twiggy Genie is a food-ordering application designed to help users discover restaurants and find dishes based on their dietary preferences, allergens, budget, and location.

The project uses a modular backend architecture built with FastAPI, MySQL, SQLAlchemy, and JWT authentication, with plans to integrate an MCP server, an AI-powered Genie Agent, and a Streamlit frontend.

## 🚀 Current Features

### Implemented

- **Database Management:** MySQL database with SQLAlchemy ORM and Alembic migrations.
- **Authentication:** JWT-based authentication with secure password hashing using Argon2.
- **Evaluation Access:** Evaluation token endpoint for creating test users and profiles.
- **Restaurant Discovery:** Search restaurants by city, cuisine, rating, price band, and availability.
- **Distance Estimation:** Haversine formula for calculating straight-line distance between coordinates.
- **Delivery ETA Estimation:** Estimated delivery time using distance, preparation time, and a delivery buffer.
- **Dietary Filtering:** Filter menus according to vegetarian and Jain preferences.
- **Allergen Filtering:** Exclude dishes containing allergens specified in the user's profile.
- **API Documentation:** Interactive API documentation through Swagger UI.

### Planned Features

- Cart management and price calculation.
- Order preview, confirmation, and order placement.
- Order status tracking.
- Separate MCP server with food-commerce tools.
- AI-powered Genie Agent for conversational food discovery and ordering.
- Streamlit-based user interface.
- End-to-end integration and evaluation.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| Password Hashing | Argon2 |
| Database Driver | PyMySQL |
| API Documentation | Swagger / OpenAPI |
| Testing | Pytest |
| Frontend | Streamlit (planned) |
| AI Integration | Genie Agent / MCP (planned) |

## 🏗️ Architecture

The intended application architecture is:

```text
              User
               |
               v
       Streamlit Frontend
          (Planned)
               |
               v
        Genie AI Agent
          (Planned)
               |
               v
          MCP Server
          (Planned)
               |
               v
         Commerce API
          (FastAPI)
               |
               v
          MySQL DB
```

The current implementation focuses on the Commerce API, database layer, authentication, and restaurant discovery.

## 📁 Project Structure

```text
twiggy-genie/
│
├── apps/
│   └── commerce_api/
│       ├── api/
│       │   ├── routes/
│       │   │   ├── health.py
│       │   │   ├── auth.py
│       │   │   ├── evaluation.py
│       │   │   └── restaurants.py
│       │   │
│       │   ├── schemas/
│       │   │   ├── auth.py
│       │   │   └── restaurant.py
│       │   │
│       │   └── security/
│       │       ├── password.py
│       │       ├── jwt.py
│       │       └── dependencies.py
│       │
│       ├── database/
│       ├── models/
│       ├── services/
│       │   └── restaurant_service.py
│       ├── config.py
│       └── main.py
│
├── data/
│   ├── raw/
│   │   └── twiggy_genie_v1/
│   └── scripts/
│       └── import_dataset.py
│
├── migrations/
│   └── alembic/
│
├── tests/
│   └── test_restaurant_service.py
│
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

*The structure above describes the current core modules; additional project files may exist.*

## ⚙️ Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/adityasodani03/Twiggy-Genie.git
cd Twiggy-Genie
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE twiggy_genie;
```

Ensure MySQL Server is running and configure your database connection.

### 5. Configure environment variables

Create a `.env` file in the project root.

```env
APP_NAME=Twiggy Genie
APP_ENV=development
DEBUG=True

DATABASE_URL=mysql+pymysql://username:password@localhost:3306/twiggy_genie

JWT_SECRET_KEY=your_secure_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Generate a secure JWT secret key rather than using the example value:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

**Security:** Never commit `.env` or expose database credentials and JWT secrets in the repository.

### 6. Apply database migrations

```bash
python -m alembic upgrade head
```

### 7. Import the dataset

Extract the provided dataset into:

```text
data/raw/twiggy_genie_v1/
```

The dataset includes restaurant, dish, and intent information.

Run the ingestion script:

```bash
python data/scripts/import_dataset.py
```

The ingestion process populates the restaurant catalogue, dishes, allergens, and their relationships.

**Note:** The importer is designed to refuse ingestion when catalogue tables are already populated. Avoid running it repeatedly against an existing populated database.

## ▶️ Running the Application

Start the FastAPI development server:

```bash
uvicorn apps.commerce_api.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### API Documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

OpenAPI schema:

```text
http://127.0.0.1:8000/openapi.json
```

## 🔑 Authentication and API Usage

### Generate an Evaluation Token

**Endpoint:** `POST /api/eval/token`

Example request:

```json
{
  "diet": "veg",
  "allergens": ["peanut"],
  "city": "Jaipur",
  "budget": 500
}
```

The endpoint creates an evaluation user and profile and returns an access token.

Use the returned token as a Bearer token in Swagger's **Authorize** option.

### Get Current User

**Endpoint:** `GET /api/auth/me`

Requires a valid Bearer token.

### Discover Restaurants

**Endpoint:** `GET /api/restaurants/`

Supports filtering by:

- City
- Cuisine
- Minimum rating
- Price band
- Restaurant availability
- Latitude and longitude

### Retrieve Restaurant Menu

**Endpoint:** `GET /api/restaurants/{restaurant_id}/menu`

Supports menu filtering and user-specific dietary and allergen restrictions.

### Get Restaurant Details

**Endpoint:** `GET /api/restaurants/{restaurant_id}`

Returns restaurant information for the requested restaurant.

## 🧪 Testing

Run the test suite:

```bash
python -m pytest -v
```

Run the restaurant service tests separately:

```bash
python -m pytest tests/test_restaurant_service.py -v
```

The implemented restaurant service tests cover:

- Haversine distance calculation.
- Estimated delivery time calculation.

Authentication and API functionality should also be verified through Swagger UI.

## 📊 Dataset Overview

The provided dataset contains:

| Data | Records |
|---|---:|
| Restaurants | 120 |
| Dishes | 3,000 |
| Sample Intents | 40 |
| Cities | 6 |
| Allergens | 7 |

The catalogue includes restaurant availability, cuisine, ratings, dish prices, dietary classifications, Jain-friendly indicators, preparation times, and allergen mappings.

## 🔐 Security Considerations

- Passwords are hashed using Argon2.
- API access is protected using JWT authentication.
- JWT tokens have configurable expiration.
- Database credentials and signing secrets are stored in environment variables.
- Restaurant descriptions and other dataset content are treated as untrusted data.

## 🗺️ Development Roadmap

| Phase | Component | Status |
|---|---|---|
| 1 | Database schema and models | Completed |
| 2 | Dataset ingestion | Completed |
| 3 | Database migrations | Completed |
| 4 | FastAPI foundation | Completed |
| 5 | JWT authentication | Completed |
| 6 | Restaurant discovery | Completed |
| 7 | Cart management | Planned |
| 8 | Order management and confirmation | Planned |
| 9 | MCP server integration | Planned |
| 10 | Genie AI Agent | Planned |
| 11 | Streamlit frontend | Planned |
| 12 | End-to-end testing and deployment | Planned |

## 👨‍💻 Author

**Aditya Sodani**

GitHub: [@adityasodani03](https://github.com/adityasodani03)

Repository: [Twiggy Genie](https://github.com/adityasodani03/Twiggy-Genie)

---

*Twiggy Genie — Making food discovery smarter, safer, and more personalized.*