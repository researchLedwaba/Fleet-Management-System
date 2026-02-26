import psycopg2
from datetime import datetime
import pandas as pd  # optional, but great for tabular results

class DatabaseConnector:
    def __init__(self, dbname, user, password, host="localhost", port=5432):
        """
        Initialize connection to PostgreSQL database.
        """
        self.conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port
        )
        self.cur = self.conn.cursor()

    def insert_status(self, vehicle_id, location, fuel_level, load_status, lon, lat):
        """
        Insert a vehicle status log into the StatusLogs table.
        Ensures lon/lat are cast to Python floats (not NumPy types).
        """
        lon = float(lon)
        lat = float(lat)
        fuel_level = float(fuel_level)

        self.cur.execute("""
            INSERT INTO StatusLogs (
                vehicle_id, location, fuel_level, load_status, timestamp, gps_location
            )
            VALUES (
                %s, %s, %s, %s, %s,
                ST_SetSRID(ST_MakePoint(%s, %s), 4326)
            );
        """, (
            vehicle_id,
            location,
            fuel_level,
            load_status,
            datetime.now(),
            lon,
            lat
        ))
        self.conn.commit()

    def fetch_latest_logs(self, limit=10, as_dataframe=True):
        """
        Fetch the most recent vehicle logs.
        Returns either a list of tuples or a Pandas DataFrame.
        """
        query = """
            SELECT log_id, vehicle_id, location, fuel_level, load_status,
                   timestamp, ST_AsText(gps_location) AS gps_coords
            FROM StatusLogs
            ORDER BY timestamp DESC
            LIMIT %s;
        """
        self.cur.execute(query, (limit,))
        rows = self.cur.fetchall()

        if as_dataframe:
            return pd.DataFrame(rows, columns=[
                "log_id", "vehicle_id", "location", "fuel_level",
                "load_status", "timestamp", "gps_coords"
            ])
        return rows

    def fetch_event_logs(self, event_keyword, limit=10, as_dataframe=True):
        """
        Fetch logs filtered by event keyword in the location field.
        Examples: 'Refuel', 'Maintenance', 'Breakdown', 'Recovery'.
        """
        query = """
            SELECT log_id, vehicle_id, location, fuel_level, load_status,
                   timestamp, ST_AsText(gps_location) AS gps_coords
            FROM StatusLogs
            WHERE location ILIKE %s
            ORDER BY timestamp DESC
            LIMIT %s;
        """
        self.cur.execute(query, (f"%{event_keyword}%", limit))
        rows = self.cur.fetchall()

        if as_dataframe:
            return pd.DataFrame(rows, columns=[
                "log_id", "vehicle_id", "location", "fuel_level",
                "load_status", "timestamp", "gps_coords"
            ])
        return rows

    def fetch_vehicle_history(self, vehicle_id, as_dataframe=True):
        """
        Fetch the full movement and event history for a specific vehicle.
        """
        query = """
            SELECT log_id, vehicle_id, location, fuel_level, load_status,
                   timestamp, ST_AsText(gps_location) AS gps_coords
            FROM StatusLogs
            WHERE vehicle_id = %s
            ORDER BY timestamp ASC;
        """
        self.cur.execute(query, (vehicle_id,))
        rows = self.cur.fetchall()

        if as_dataframe:
            return pd.DataFrame(rows, columns=[
                "log_id", "vehicle_id", "location", "fuel_level",
                "load_status", "timestamp", "gps_coords"
            ])
        return rows

    def close(self):
        """
        Close database connection cleanly.
        """
        self.cur.close()
        self.conn.close()


