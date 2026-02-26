from database import DatabaseConnector
from vehicle import Vehicle
from fleet_simulator import FleetSimulator

if __name__ == "__main__":
    db = DatabaseConnector(dbname="fleet_management", user="postgres", password="Kion2026")

    vehicles = [
        Vehicle(1, "HaulTruck", 120, "tonnes"),
        Vehicle(2, "Loader", 60, "tonnes"),
        Vehicle(3, "Excavator", 80, "tonnes"),
    ]

    sim = FleetSimulator(db, vehicles)

    for _ in range(3):  # simulate 3 steps
        sim.simulate_step()

    # Fetch and display latest logs
    logs = db.fetch_latest_logs(limit=5)
    print(logs)

    db.close()

