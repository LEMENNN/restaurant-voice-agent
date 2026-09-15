import sqlite3

from langchain_core.tools import tool

class CreateReservationTool:

    def __init__(self, db_path="restaurant.db"):
        self.db_path = db_path
        
    def create(self, date: str, time: str, guests: int, customer_name: str) -> dict:
        """
        Create a reservation.

        Args:
            date: Reservation date in YYYY-MM-DD format.
            time: Reservation time in HH:MM format.
            guests: Number of guests.
            customer_name: Name of the customer.
        """

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id FROM tables
            WHERE capacity >= ? AND id NOT IN 
            (SELECT table_id FROM reservations WHERE date = ? AND time = ?) 
            ORDER BY capacity ASC
            """,
            (guests, date, time))

        table = cursor.fetchone()

        if table:
            restaurant_id = 1
            table_id = table[0]
            cursor.execute("""
                INSERT INTO reservations (restaurant_id, table_id, date, time, guests, customer_name)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (restaurant_id, table_id, date, time, guests, customer_name))
            conn.commit()
            conn.close()

            return {
                "success": True,
                "date": date,
                "time": time,
                "guests": guests,
                "customer_name": customer_name
            }
        else:
            conn.close()
            return {
                "success": False,
                "message": "No available tables for the specified date, time, and number of guests."
            }

reservation_service = CreateReservationTool()

@tool
def create_reservation(date: str, time: str, guests: int, customer_name: str) -> dict:
    """Create a reservation for a restaurant."""

    return reservation_service.create(
        date=date,
        time=time,
        guests=guests,
        customer_name=customer_name
    )