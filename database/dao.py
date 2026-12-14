from database.DB_connect import DBConnect
from model.magazzino import Magazzino

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """

    @staticmethod
    def get_all_magazzini() -> dict[int, Magazzino] | None:
        cnx = DBConnect.get_connection()
        result = {}
        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = "SELECT * FROM magazzino"
        try:
            cursor.execute(query)
            for row in cursor:
                magazzino = Magazzino(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"],
                    superficie=row["superficie"],
                    capienza=row["capienza"],
                    attivo=row["attivo"],
                )
                result[magazzino.id] = magazzino
        except Exception as e:
            print(f"Errore durante la query get_all_magazzini: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result

    @staticmethod
    def get_rotte_by_year(year: int) -> list[dict] | None:
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """
            SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada
            FROM rotta
            WHERE anno <= %s
        """
        try:
            cursor.execute(query, (year,))
            for row in cursor:
                result.append({
                    "id_m1": row["id_magazzino1"],
                    "id_m2": row["id_magazzino2"],
                    "distanza": float(row["distanza"]),
                    "tipo_strada": row["tipo_strada"],
                })
        except Exception as e:
            print(f"Errore durante la query get_rotte_by_year: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result
