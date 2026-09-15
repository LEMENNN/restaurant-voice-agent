import sqlite3

from langchain_core.tools import tool


class ModifyReservationTool:

    def __init__(self, db_path="restaurant.db"):
        self.db_path = db_path

    def modify(
        self,
        customer_name: str,
        current_date: str,
        current_time: str,
        new_date: str,
        new_time: str,
        new_guests: int
    ) -> dict:

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Recherche de la réservation actuelle
        cursor.execute("""
            SELECT id
            FROM reservations
            WHERE customer_name = ?
            AND date = ?
            AND time = ?
        """, (
            customer_name,
            current_date,
            current_time
        ))

        reservation = cursor.fetchone()

        if not reservation:
            conn.close()

            return {
                "success": False,
                "message": "Aucune réservation trouvée avec ces informations."
            }

        reservation_id = reservation[0]

        # Vérification de la disponibilité du nouveau créneau
        cursor.execute("""
            SELECT id, capacity
            FROM tables
            WHERE capacity >= ?
            AND id NOT IN (
                SELECT table_id
                FROM reservations
                WHERE date = ?
                AND time = ?
                AND id != ?
            )
            ORDER BY capacity ASC
            LIMIT 1
        """, (
            new_guests,
            new_date,
            new_time,
            reservation_id
        ))

        table = cursor.fetchone()

        if not table:
            conn.close()

            return {
                "success": False,
                "message": "Le nouveau créneau n'est pas disponible."
            }

        new_table_id = table[0]

        # Modification de la réservation
        cursor.execute("""
            UPDATE reservations
            SET table_id = ?,
                date = ?,
                time = ?,
                guests = ?
            WHERE id = ?
        """, (
            new_table_id,
            new_date,
            new_time,
            new_guests,
            reservation_id
        ))

        conn.commit()
        conn.close()

        return {
            "success": True,
            "customer_name": customer_name,
            "date": new_date,
            "time": new_time,
            "guests": new_guests
        }


modify_reservation_service = ModifyReservationTool()


@tool
def modify_reservation(
    customer_name: str,
    current_date: str,
    current_time: str,
    new_date: str,
    new_time: str,
    new_guests: int
) -> dict:
    """Modifie une réservation existante. Vérifie la disponibilité du nouveau créneau avant de modifier la réservation."""

    return modify_reservation_service.modify(
        customer_name=customer_name,
        current_date=current_date,
        current_time=current_time,
        new_date=new_date,
        new_time=new_time,
        new_guests=new_guests
    )