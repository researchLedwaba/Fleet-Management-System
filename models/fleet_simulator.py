import random
import networkx as nx
import numpy as np

def interpolate_points(start, end, steps=5):
    lon1, lat1 = start
    lon2, lat2 = end
    lons = np.linspace(lon1, lon2, steps)
    lats = np.linspace(lat1, lat2, steps)
    return list(zip(lons, lats))

class FleetSimulator:
    def __init__(self, db_connector, vehicles):
        self.db = db_connector
        self.locations = {
            "Pit A": (28.2300, -25.7450),
            "Pit B": (28.2400, -25.7500),
            "Crusher": (28.2350, -25.7470),
            "Workshop": (28.2293, -25.7461)
        }

        # Build graph with distances
        self.graph = nx.Graph()
        self.graph.add_edge("Pit A", "Crusher", distance=500)
        self.graph.add_edge("Pit B", "Crusher", distance=700)
        self.graph.add_edge("Workshop", "Pit A", distance=300)
        self.graph.add_edge("Workshop", "Pit B", distance=400)

        self.vehicles = vehicles

    def move_vehicle_along_route(self, vehicle, destination):
        start = vehicle.location
        path = nx.shortest_path(self.graph, source=start, target=destination, weight="distance")

        # Walk through each edge in path
        for i in range(len(path) - 1):
            start_loc = self.locations[path[i]]
            end_loc = self.locations[path[i+1]]
            points = interpolate_points(start_loc, end_loc, steps=5)

            for lon, lat in points:
                vehicle.move(lon, lat, path[i+1])
                # Toggle load/unload
                if path[i+1] in ["Pit A", "Pit B"]:
                    vehicle.load_status = True
                elif path[i+1] == "Crusher":
                    vehicle.load_status = False

                # Log each step
                self.db.insert_status(vehicle.vehicle_id, vehicle.location,
                                      vehicle.fuel_level, vehicle.load_status,
                                      lon, lat)

    def simulate_step(self):
        for v in self.vehicles:
            destination = random.choice(list(self.locations.keys()))
            self.move_vehicle_along_route(v, destination)

