import sqlite3

from langchain_core.tools import tool


class CancelReservationTool:

    def __init__(self, db_path="restaurant.db"):
        self.db_path = db_path

    def cancel(
        self,
        customer_name: str,
        date: str,
        time: str
    ) -> dict:

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Recherche de la réservation
        cursor.execute("""
            SELECT id, guests
            FROM reservations
            WHERE customer_name = ?
            AND date = ?
            AND time = ?
        """, (
            customer_name,
            date,
            time
        ))

        reservation = cursor.fetchone()

        if not reservation:
            conn.close()

            return {
                "success": False,
                "message": "Aucune réservation trouvée avec ces informations."
            }

        reservation_id = reservation[0]
        guests = reservation[1]

        # Suppression de la réservation
        cursor.execute("""
            DELETE FROM reservations
            WHERE id = ?
        """, (reservation_id,))

        conn.commit()
        conn.close()

        return {
            "success": True,
            "date": date,
            "time": time,
            "guests": guests,
            "customer_name": customer_name
        }


cancel_reservation_service = CancelReservationTool()


@tool
def cancel_reservation(
    customer_name: str,
    date: str,
    time: str
) -> dict:
    """Annule une réservation existante à partir du nom du client, de la date et de l'heure."""

    return cancel_reservation_service.cancel(
        customer_name=customer_name,
        date=date,
        time=time
    )