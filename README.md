# Bus Reservation API

A FastAPI backend for managing buses and trips with SQLAlchemy and a SQL database. The `feature/add-trip` branch builds on `feature/add-bus` and adds trip CRUD. Passenger bookings and seat reservations are not included.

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
│       ├── buses.py
│       └── trips.py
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
| `POST` | `/trips` | Add a trip for an existing bus |
| `GET` | `/trips` | List trips |
| `GET` | `/trips/{trip_id}` | Get a trip |
| `PUT` | `/trips/{trip_id}` | Replace trip details |
| `DELETE` | `/trips/{trip_id}` | Delete a trip |

Bus fields: `bus_number`, `operator`, `bus_type`, and `capacity`.

Trip fields: `bus_id`, `origin`, `destination`, `departure_time`, `arrival_time`, and `fare`. Times must be valid ISO 8601 datetimes, must either both include a timezone or both omit it, and arrival must be after departure. Origin and destination must differ.

## Run tests

```powershell
pytest
```
