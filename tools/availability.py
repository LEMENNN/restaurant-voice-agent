import sqlite3

from langchain_core.tools import tool


class AvailabilityTool:

    def __init__(self, db_path="restaurant.db"):
        self.db_path = db_path

    def check(self, date: str, time: str, guests: int) -> dict:

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, capacity
            FROM tables
            WHERE capacity >= ?
            AND id NOT IN (
                SELECT table_id
                FROM reservations
                WHERE date = ?
                AND time = ?
            )
            ORDER BY capacity ASC
            LIMIT 1
        """, (guests, date, time))

        table = cursor.fetchone()
        conn.close()

        if table:
            return {
                "available": True,
                "capacity": table[1],
                "date": date,
                "time": time,
                "guests": guests
            }

        return {
            "available": False,
            "date": date,
            "time": time,
            "guests": guests
        }


availability_service = AvailabilityTool()


@tool
def check_availability(date: str, time: str, guests: int) -> dict:
    """Vérifie la disponibilité d'une table."""

    return availability_service.check(
        date=date,
        time=time,
        guests=guests
    )
