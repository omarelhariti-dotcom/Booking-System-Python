from __future__ import annotations

from typing import Any

import pandas as pd

from database import CSVStorage


class UserManager:
    """Handle user creation, validation, search, update, and deletion."""

    def __init__(self, storage: CSVStorage):
        self.storage = storage

    def _next_user_id(self) -> int:
        dataframe = self.storage.get_all()
        if dataframe.empty:
            return 1
        existing_ids = pd.to_numeric(dataframe["ID"], errors="coerce").dropna().astype(int)
        return int(existing_ids.max()) + 1 if not existing_ids.empty else 1

    @staticmethod
    def validate_age(age: str) -> int | None:
        if not age:
            return None
        age_text = age.strip()
        if not age_text.isdigit():
            raise ValueError("Age must be a valid number.")
        return int(age_text)

    @staticmethod
    def validate_email(email: str) -> str:
        value = email.strip()
        if not value:
            raise ValueError("Email cannot be empty.")
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Email format is invalid.")
        local_part, domain = value.split("@", 1)
        if not local_part or "." not in domain:
            raise ValueError("Email format is invalid.")
        return value

    @staticmethod
    def validate_gender(gender: str) -> str | None:
        if not gender:
            return None
        value = gender.strip().upper()
        if value not in {"M", "F"}:
            raise ValueError("Gender must be 'M' or 'F'.")
        return value

    def add_user(
        self,
        full_name: str,
        email: str,
        age: str = "",
        gender: str = "",
        description: str = "",
    ) -> int:
        if not full_name.strip():
            raise ValueError("Full name cannot be empty.")

        normalized_name = full_name.strip().title()
        normalized_email = self.validate_email(email)
        normalized_age = self.validate_age(age)
        normalized_gender = self.validate_gender(gender)

        user_id = self._next_user_id()
        row = {
            "ID": user_id,
            "Full_Name": normalized_name,
            "Email": normalized_email,
            "Age": normalized_age if normalized_age is not None else "",
            "Gender": normalized_gender if normalized_gender is not None else "",
            "Booking_Date": "",
            "Description": description.strip(),
        }
        self.storage.append_row(row)
        return user_id

    def list_users(self) -> pd.DataFrame:
        return self.storage.get_all()

    def search_users(self, search_term: str) -> pd.DataFrame:
        dataframe = self.storage.get_all()
        if dataframe.empty:
            return dataframe

        term = search_term.strip().lower()
        mask = dataframe["Full_Name"].astype(str).str.lower().str.contains(term, na=False) | dataframe["Email"].astype(str).str.lower().str.contains(term, na=False)
        return dataframe.loc[mask].reset_index(drop=True)

    def update_user(self, user_id: int, updates: dict[str, Any]) -> bool:
        dataframe = self.storage.get_all()
        mask = dataframe["ID"] == user_id
        if not mask.any():
            return False

        row_index = dataframe.index[mask][0]
        if "Full_Name" in updates and updates["Full_Name"]:
            dataframe.at[row_index, "Full_Name"] = str(updates["Full_Name"]).strip().title()
        if "Email" in updates and updates["Email"]:
            dataframe.at[row_index, "Email"] = self.validate_email(str(updates["Email"]))
        if "Age" in updates and updates["Age"]:
            dataframe.at[row_index, "Age"] = self.validate_age(str(updates["Age"]))
        if "Gender" in updates and updates["Gender"]:
            dataframe.at[row_index, "Gender"] = self.validate_gender(str(updates["Gender"]))
        if "Description" in updates and updates["Description"]:
            dataframe.at[row_index, "Description"] = str(updates["Description"]).strip()

        self.storage.update(dataframe)
        return True

    def delete_user(self, user_id: int) -> bool:
        dataframe = self.storage.get_all()
        mask = dataframe["ID"] == user_id
        if not mask.any():
            return False

        updated_frame = dataframe.loc[~mask].reset_index(drop=True)
        self.storage.update(updated_frame)
        return True
