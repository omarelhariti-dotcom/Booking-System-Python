from __future__ import annotations

from pathlib import Path

from bookings import BookingManager
from database import CSVStorage
from users import UserManager

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_FILE = PROJECT_ROOT / "user_data.csv"


def read_non_empty_input(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def read_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Please enter a valid integer.")


def confirm(prompt: str) -> bool:
    answer = input(f"{prompt} [y/N]: ").strip().lower()
    return answer in {"y", "yes"}


def print_users(users_frame) -> None:
    if users_frame.empty:
        print("No users found.")
        return
    print(users_frame.to_string(index=False))


def run_menu(storage: CSVStorage, users_manager: UserManager, bookings_manager: BookingManager) -> None:
  try:
    while True:
        print("\nBooking Management System")
        print("1. Add user")
        print("2. Display all users")
        print("3. Search users")
        print("4. Update user")
        print("5. Delete user")
        print("6. Book a date")
        print("7. Show booking availability")
        print("8. Exit")

        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                full_name = read_non_empty_input("Full name: ")
                email = read_non_empty_input("Email: ")
                age_input = input("Age (optional): ").strip()
                gender_input = input("Gender (M/F) (optional): ").strip()
                description = input("Description (optional): ").strip()
                user_id = users_manager.add_user(
                    full_name=full_name,
                    email=email,
                    age=age_input,
                    gender=gender_input,
                    description=description,
                )
                print(f"User added successfully with ID {user_id}.")

            elif choice == "2":
                print_users(users_manager.list_users())

            elif choice == "3":
                search_term = read_non_empty_input("Enter name or email to search: ")
                print_users(users_manager.search_users(search_term))

            elif choice == "4":
                user_id = read_int("Enter user ID to update: ")
                updates = {}

                new_name = input("New full name (leave blank to keep): ").strip()
                if new_name:
                    updates["Full_Name"] = new_name

                new_email = input("New email (leave blank to keep): ").strip()
                if new_email:
                    updates["Email"] = new_email

                new_age = input("New age (leave blank to keep): ").strip()
                if new_age:
                    updates["Age"] = new_age

                new_gender = input("New gender (M/F, leave blank to keep): ").strip()
                if new_gender:
                    updates["Gender"] = new_gender

                new_description = input("New description (leave blank to keep): ").strip()
                if new_description:
                    updates["Description"] = new_description

                if users_manager.update_user(user_id, updates):
                    print("User updated successfully.")
                else:
                    print("User ID not found.")

            elif choice == "5":
                user_id = read_int("Enter user ID to delete: ")
                if confirm(f"Delete user {user_id}?"):
                    if users_manager.delete_user(user_id):
                        print("User deleted.")
                    else:
                        print("User ID not found.")

            elif choice == "6":
                user_id = read_int("Enter user ID to book a date for: ")
                booking_date = read_non_empty_input("Booking date (YYYY-MM-DD): ")
                bookings_manager.book_date(user_id, booking_date)
                print("Booking recorded successfully.")

            elif choice == "7":
                print(bookings_manager.get_availability_report())

            elif choice == "8":
                print("Saving data and exiting...")
                storage.save()
                break

            else:
                print("Unknown option. Please select a valid menu item.")

        except ValueError as error:
            print(f"Validation error: {error}")
        except KeyError as error:
            print(f"Error: {error}")
        except RuntimeError as error:
            print(f"System error: {error}")
        except KeyboardInterrupt:
            print("\nProgram interrupted. Saving data...")
            storage.save()
            break
  except Exception as error:
    print(f"Unexpected error: {error}")
    storage.save()


if __name__ == "__main__":
    storage = CSVStorage(DATA_FILE)
    users_manager = UserManager(storage)
    bookings_manager = BookingManager(storage)

    print("Booking System started successfully.")
    run_menu(storage, users_manager, bookings_manager)
