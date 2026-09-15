import sqlite3

from langchain_core.tools import tool


class SearchReservationTool:

    def __init__(self, db_path="restaurant.db"):
        self.db_path = db_path

    def search(
        self,
        customer_name: str,
        date: str | None = None,
        time: str | None = None
    ) -> dict:

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = """
            SELECT date, time, guests
            FROM reservations
            WHERE customer_name = ?
        """

        params = [customer_name]

        if date is not None:
            query += " AND date = ?"
            params.append(date)

        if time is not None:
            query += " AND time = ?"
            params.append(time)

        query += " ORDER BY date, time"

        cursor.execute(query, params)

        reservations = cursor.fetchall()

        conn.close()

        if not reservations:
            return {
                "found": False,
                "message": "Aucune réservation trouvée."
            }

        results = []

        for reservation in reservations:
            results.append({
                "date": reservation[0],
                "time": reservation[1],
                "guests": reservation[2]
            })

        return {
            "found": True,
            "customer_name": customer_name,
            "count": len(results),
            "reservations": results
        }


search_reservation_service = SearchReservationTool()


@tool
def search_reservation(
    customer_name: str,
    date: str | None = None,
    time: str | None = None
) -> dict:
    """Recherche les réservations d'un client. La date et l'heure sont optionnelles."""

    return search_reservation_service.search(
        customer_name=customer_name,
        date=date,
        time=time
    )