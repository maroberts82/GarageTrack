import os
import sqlite3
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import AsyncIterator, Iterator

from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel, Field


class VehicleCreate(BaseModel):
    make: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1886, le=2100)


class Vehicle(VehicleCreate):
    id: int


def initialize_database(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with connect_database(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                make TEXT NOT NULL,
                model TEXT NOT NULL,
                year INTEGER NOT NULL
            )
            """
        )


@contextmanager
def connect_database(database_path: Path) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    initialize_database(app.state.database_path)
    yield


def create_app(database_path: Path | None = None) -> FastAPI:
    app = FastAPI(title="GarageTrack", lifespan=lifespan)
    app.state.database_path = database_path or Path(
        os.getenv("GARAGETRACK_DATABASE", "garage_track.db")
    )

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    @app.post(
        "/vehicles",
        response_model=Vehicle,
        status_code=status.HTTP_201_CREATED,
    )
    def create_vehicle(vehicle: VehicleCreate, request: Request) -> Vehicle:
        with connect_database(request.app.state.database_path) as connection:
            cursor = connection.execute(
                "INSERT INTO vehicles (make, model, year) VALUES (?, ?, ?)",
                (vehicle.make, vehicle.model, vehicle.year),
            )
            row = connection.execute(
                "SELECT id, make, model, year FROM vehicles WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
        return Vehicle(**dict(row))

    @app.get("/vehicles", response_model=list[Vehicle])
    def list_vehicles(request: Request) -> list[Vehicle]:
        with connect_database(request.app.state.database_path) as connection:
            rows = connection.execute(
                "SELECT id, make, model, year FROM vehicles ORDER BY id"
            ).fetchall()
        return [Vehicle(**dict(row)) for row in rows]

    @app.get("/vehicles/{vehicle_id}", response_model=Vehicle)
    def get_vehicle(vehicle_id: int, request: Request) -> Vehicle:
        with connect_database(request.app.state.database_path) as connection:
            row = connection.execute(
                "SELECT id, make, model, year FROM vehicles WHERE id = ?",
                (vehicle_id,),
            ).fetchone()
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehicle not found",
            )
        return Vehicle(**dict(row))

    return app


app = create_app()
