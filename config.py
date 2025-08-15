from pydantic import BaseModel
import os

class Settings(BaseModel):
    app_env: str = os.getenv("APP_ENV", "dev")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./mobility.sqlite3")
    here_api_key: str | None = os.getenv("HERE_API_KEY")
    tomtom_api_key: str | None = os.getenv("TOMTOM_API_KEY")
    mapbox_token: str | None = os.getenv("MAPBOX_TOKEN")
    uber_server_token: str | None = os.getenv("UBER_SERVER_TOKEN")
    metro_gtfs_url: str | None = os.getenv("METRO_GTFS_URL")

settings = Settings()
