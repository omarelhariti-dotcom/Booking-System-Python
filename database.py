from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd


class CSVStorage:
    """Manage CSV persistence for the booking system using pandas."""

    DEFAULT_COLUMNS = [
        "ID",
        "Full_Name",
        "Email",
        "Age",
        "Gender",
        "Booking_Date",
        "Description",
    ]

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_file_exists()
        self.dataframe = self._load_dataframe()

    def _ensure_file_exists(self) -> None:
        if not self.path.exists():
            self.path.touch()

    def _load_dataframe(self) -> pd.DataFrame:
        try:
            dataframe = pd.read_csv(self.path)
        except (FileNotFoundError, pd.errors.EmptyDataError):
            dataframe = pd.DataFrame(columns=self.DEFAULT_COLUMNS)
        except csv.Error as exc:
            raise RuntimeError(f"Unable to read CSV data: {exc}") from exc

        for column in self.DEFAULT_COLUMNS:
            if column not in dataframe.columns:
                dataframe[column] = ""

        dataframe["ID"] = pd.to_numeric(dataframe["ID"], errors="coerce").fillna(0).astype(int)
        dataframe = dataframe.where(pd.notna(dataframe), "")
        return dataframe

    def load(self) -> pd.DataFrame:
        self.dataframe = self._load_dataframe()
        return self.dataframe.copy()

    def save(self) -> None:
        try:
            dataframe_to_save = self.dataframe.copy()
            dataframe_to_save["ID"] = dataframe_to_save["ID"].astype(int)
            dataframe_to_save.to_csv(self.path, index=False)
        except (OSError, csv.Error) as exc:
            raise RuntimeError(f"Unable to save CSV data: {exc}") from exc

    def get_all(self) -> pd.DataFrame:
        return self.dataframe.copy()

    def update(self, dataframe: pd.DataFrame) -> None:
        self.dataframe = dataframe.copy()
        self.save()

    def append_row(self, row: dict[str, Any]) -> None:
        normalized_row = {column: row.get(column, "") for column in self.DEFAULT_COLUMNS}
        self.dataframe = pd.concat([self.dataframe, pd.DataFrame([normalized_row])], ignore_index=True)
        self.save()


class DateHelpers:
    @staticmethod
    def parse_date(date_text: str) -> datetime:
        try:
            return datetime.strptime(date_text.strip(), "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Booking date must be in YYYY-MM-DD format.") from exc

    @staticmethod
    def format_date(value: datetime) -> str:
        return value.strftime("%Y-%m-%d")

    @staticmethod
    def build_calendar(days: int = 30) -> list[datetime]:
        today = datetime.now().date()
        return [datetime.combine(today + timedelta(days=offset), datetime.min.time()) for offset in range(days)]
