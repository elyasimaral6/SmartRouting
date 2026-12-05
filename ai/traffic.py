from dataclasses import dataclass
import random


@dataclass
class TrafficInfo:
    level: str
    factor: float
    color: str
    speed: int


class TrafficModel:

    def __init__(self):

        self.highway_table = {
            "motorway": (0.55, 95, "🟢"),
            "trunk": (0.70, 80, "🟢"),
            "primary": (0.90, 65, "🟡"),
            "secondary": (1.10, 50, "🟡"),
            "tertiary": (1.25, 40, "🟠"),
            "residential": (1.45, 30, "🔴"),
            "service": (1.60, 20, "🔴"),
            "living_street": (1.50, 25, "🔴"),
            "road": (1.30, 35, "🟠"),
            "unclassified": (1.40, 30, "🟠"),
            "pedestrian": (2.00, 5, "🔴"),
            "footway": (2.00, 5, "🔴"),
            "cycleway": (1.80, 15, "🔴"),
            "track": (1.70, 20, "🔴"),
        }


        self._random_traffic = {}
        self._update_counter = 0

    def normalize(self, highway):

        if highway is None:
            return "residential"
        if isinstance(highway, list):
            return highway[0] if highway else "residential"

        if isinstance(highway, (int, float)):
            return "residential"
        return str(highway)

    def get_highway_type(self, edge):

        highway = edge.get("highway")

        if highway is None:
            osm_type = edge.get("osm:highway")
            if osm_type:
                highway = osm_type

        if highway is None:
            highway = edge.get("type", "residential")

        return self.normalize(highway)

    def factor(self, highway):
        highway = self.normalize(highway)
        return self.highway_table.get(highway, (1.30, 35, "🟡"))[0]

    def speed(self, highway):
        highway = self.normalize(highway)
        return self.highway_table.get(highway, (1.30, 35, "🟡"))[1]

    def traffic_icon(self, highway):
        highway = self.normalize(highway)
        return self.highway_table.get(highway, (1.30, 35, "🟡"))[2]

    def traffic_level(self, highway):
        f = self.factor(highway)
        if f <= 0.80:
            return "Smooth"
        elif f <= 1.20:
            return "Moderate"
        elif f <= 1.50:
            return "Heavy"
        return "Very Heavy"

    def traffic_color(self, highway):
        f = self.factor(highway)
        if f <= 0.80:
            return "#27ae60"
        elif f <= 1.20:
            return "#f1c40f"
        elif f <= 1.50:
            return "#e67e22"
        return "#e74c3c"

    def edge_info(self, edge):

        highway = self.get_highway_type(edge)
        return TrafficInfo(
            level=self.traffic_level(highway),
            factor=self.factor(highway),
            color=self.traffic_color(highway),
            speed=self.speed(highway)
        )

    def edge_cost(self, edge):

        length = edge.get("length", 1)
        info = self.edge_info(edge)

        return length * info.factor

    def travel_time(self, edge):
        length = edge.get("length", 1)
        info = self.edge_info(edge)
        km = length / 1000
        hour = km / info.speed if info.speed > 0 else 0.1
        return hour * 60

    def get_traffic_status(self, edge):
        highway = self.get_highway_type(edge)
        icon = self.traffic_icon(highway)
        level = self.traffic_level(highway)
        return f"{icon} {level}"

    def random_event(self):
        r = random.random()
        if r < 0.05:
            return {"title": "Accident", "factor": 2.0, "icon": "🚗"}
        elif r < 0.12:
            return {"title": "Heavy Traffic", "factor": 1.6, "icon": "🚦"}
        elif r < 0.18:
            return {"title": "Roadworks", "factor": 1.7, "icon": "🚧"}
        return None

    def get_route_traffic_summary(self, route, graph):
        if not route or len(route) < 2:
            return "Invalid route"

        levels = []
        total_length = 0
        heavy_count = 0

        for i in range(len(route) - 1):
            try:
                edge_data = graph.get_edge_data(route[i], route[i + 1])
                if edge_data:
                    first_key = next(iter(edge_data))
                    edge = edge_data[first_key]
                    info = self.edge_info(edge)
                    levels.append(info.level)
                    total_length += edge.get("length", 0)
                    if info.level in ["Heavy", "Very Heavy"]:
                        heavy_count += 1
            except:
                continue

        if not levels:
             return "No data"


        heavy_percent = (heavy_count / len(levels)) * 100

        status = "🟢" if heavy_percent < 20 else "🟡" if heavy_percent < 50 else "🔴"

        return f"{status} {heavy_percent:.0f}% Heavy | {len(levels)} segments"


traffic = TrafficModel()