import random

class Vehicle:
    def __init__(self, vehicle_id, type, capacity, capacity_unit, fuel_level=500.0):
        self.vehicle_id = vehicle_id
        self.type = type
        self.capacity = capacity
        self.capacity_unit = capacity_unit
        self.fuel_level = fuel_level
        self.load_status = False
        self.location = "Workshop"
        self.lon, self.lat = 28.2293, -25.7461  # default workshop coords

    def move(self, lon, lat, new_location):
        self.lon, self.lat = lon, lat
        self.location = new_location
        self.consume_fuel(random.uniform(5, 20))

    def consume_fuel(self, amount):
        self.fuel_level = max(0, self.fuel_level - amount)
