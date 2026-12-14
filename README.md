# Bus Reservation API

A FastAPI backend for managing buses with SQLAlchemy and a SQL database. The `feature/add-bus` branch exposes bus CRUD only; trip endpoints are added on `feature/add-trip`. Passenger bookings and seat reservations are not included.

## Folder structure

```text
Bus-Reservation/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── routers/
│       ├── __init__.py
│       └── buses.py
├── tests/
│   └── test_api.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Run locally

Python 3.10 or later is recommended.

```powershell
py -m venv myenv
.\myenv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

By default, the API uses a local SQLite database at `bus_reservation.db`. Set `DATABASE_URL` to use another SQLAlchemy-supported database, such as PostgreSQL:

```text
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/bus_reservation
```

For PostgreSQL, install a matching driver (for example, `pip install "psycopg[binary]"`). The database and its schema must exist before starting the API.

Interactive API documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/buses` | Add a bus |
| `GET` | `/buses` | List buses |
| `GET` | `/buses/{bus_id}` | Get a bus |
| `PUT` | `/buses/{bus_id}` | Replace bus details |
| `DELETE` | `/buses/{bus_id}` | Delete a bus (returns `409` if trips use it) |

Bus fields: `bus_number`, `operator`, `bus_type`, and `capacity`.

## Run tests

```powershell
pytest
```
