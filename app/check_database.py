"""Run database tests DB1 and DB2 on a new temporary database, never the real one."""

from pathlib import Path
import sqlite3
import tempfile

import pawmatch_auth
from pawmatch_animals import initialise_animals_table
from pawmatch_matching import initialise_matching_tables, save_questionnaire_response

ANSWERS = {
    "housing_level": 2,
    "garden_access": True,
    "hours_left_alone": 4,
    "has_children": False,
    "preferred_activity_level": 2,
    "preferred_species": "Dog",
    "preferred_size": "Medium",
}


def check_structure() -> None:
    """DB1: list every table, column, primary key and foreign key."""
    print("DB1: tables created from a clean start")
    with pawmatch_auth.get_connection() as connection:
        for table in ("users", "animals", "questionnaire_responses", "match_results"):
            print(f"\n{table}")
            for column in connection.execute(f"PRAGMA table_info({table})"):
                key = "  PRIMARY KEY" if column["pk"] else ""
                print(f"   {column['name']} {column['type']}{key}")
            for link in connection.execute(f"PRAGMA foreign_key_list({table})"):
                print(f"   FOREIGN KEY {link['from']} -> {link['table']}.{link['to']}")


def check_user_link() -> None:
    """DB2: save one valid response, then try a user_id that does not exist."""
    print("\nDB2: responses must belong to a real user")
    pawmatch_auth.create_user("Test User", "test@example.com", 30, "Password123")
    user_id = pawmatch_auth.authenticate_user("test@example.com", "Password123")["user_id"]
    response_id = save_questionnaire_response(user_id, ANSWERS)
    print(f"   Valid user {user_id}: saved as response {response_id}")
    try:
        save_questionnaire_response(9999, ANSWERS)
        print("   User 9999: SAVED (test failed)")
    except sqlite3.IntegrityError as error:
        print(f"   User 9999: rejected ({error})")
    with pawmatch_auth.get_connection() as connection:
        total = connection.execute("SELECT COUNT(*) FROM questionnaire_responses").fetchone()[0]
    print(f"   Responses stored: {total}")


if __name__ == "__main__":
    # The temporary folder is deleted afterwards, so the real database never changes.
    with tempfile.TemporaryDirectory() as folder:
        pawmatch_auth.DATABASE_PATH = Path(folder) / "clean_start.db"
        pawmatch_auth.initialise_database()
        initialise_animals_table()
        initialise_matching_tables()
        check_structure()
        check_user_link()
