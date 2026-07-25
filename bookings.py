from __future__ import annotations

from collections import Counter

import pandas as pd

from database import CSVStorage, DateHelpers


class BookingManager:
    """Manage booking date validation and availability reporting."""

    def __init__(self, storage: CSVStorage):
        self.storage = storage

    def _get_booking_dates(self) -> list[str]:
        dataframe = self.storage.get_all()
        return [str(value).strip() for value in dataframe["Booking_Date"].astype(str) if str(value).strip()]

    def book_date(self, user_id: int, booking_date: str) -> None:
        dataframe = self.storage.get_all()
        if not (dataframe["ID"] == user_id).any():
            raise KeyError("User ID not found.")

        parsed_date = DateHelpers.parse_date(booking_date)
        formatted_date = DateHelpers.format_date(parsed_date)

        occupied_dates = self._get_booking_dates()
        if formatted_date in occupied_dates:
            raise ValueError("Booking date is already taken.")

        row_index = dataframe.index[dataframe["ID"] == user_id][0]
        dataframe.at[row_index, "Booking_Date"] = formatted_date
        self.storage.update(dataframe)

    def get_availability_report(self) -> str:
        dataframe = self.storage.get_all()
        booked_dates = [str(value).strip() for value in dataframe["Booking_Date"].astype(str) if str(value).strip()]
        booked_counter = Counter(booked_dates)

        lines = ["Booking availability:"]
        for day in DateHelpers.build_calendar(30):
            day_text = DateHelpers.format_date(day)
            status = "occupied" if booked_counter.get(day_text, 0) > 0 else "available"
            lines.append(f"- {day_text}: {status}")
        return "\n".join(lines)
