from __future__ import annotations

import time
from typing import Dict, List, Optional, Tuple
import networkx as nx
from ai.environment import RoutingEnvironment
from ai.q_learning import QLearningAgent


class RoutingEngine:


    def __init__(self, graph: nx.MultiDiGraph, traffic_manager):
        self.graph = graph
        self.traffic = traffic_manager
        self.environment: Optional[RoutingEnvironment] = None
        self.agent: Optional[QLearningAgent] = None





    def _edge_data(self, node1: int, node2: int) -> Optional[Dict]:
        edge_data = self.graph.get_edge_data(node1, node2)
        if not edge_data:
            return None
        first_key = min(
            edge_data,
            key=lambda key: edge_data[key].get("length", float("inf"))
        )
        return edge_data[first_key]

    @staticmethod
    def _distance(point_a, point_b) -> float:
        return ((point_a[0] - point_b[0]) ** 2 + (point_a[1] - point_b[1]) ** 2) ** 0.5





    def _build_route_subgraph(
        self,
        start_node: int,
        goal_node: int,
        padding_degrees: float = 0.01,
    ) -> nx.MultiDiGraph:

        start_x = self.graph.nodes[start_node]["x"]
        start_y = self.graph.nodes[start_node]["y"]
        goal_x = self.graph.nodes[goal_node]["x"]
        goal_y = self.graph.nodes[goal_node]["y"]

        north = max(start_y, goal_y) + padding_degrees
        south = min(start_y, goal_y) - padding_degrees
        east = max(start_x, goal_x) + padding_degrees
        west = min(start_x, goal_x) - padding_degrees

        nodes_in_area = [
            node for node, data in self.graph.nodes(data=True)
            if south <= data["y"] <= north and west <= data["x"] <= east
        ]

        subgraph = self.graph.subgraph(nodes_in_area).copy()

        if not nx.has_path(subgraph.to_undirected(), start_node, goal_node):
            print("⚠️ Local subgraph was incomplete, using the full graph for training")
            return self.graph

        return subgraph

    def prepare_ai(self, start_node: int, goal_node: int):
        route_graph = self._build_route_subgraph(start_node, goal_node)

        print(f"📍 Training subgraph: {route_graph.number_of_nodes()} nodes "
f"(out of {self.graph.number_of_nodes()} total graph nodes)")

        self.environment = RoutingEnvironment(
            route_graph,
            start_node,
            goal_node,
            self.traffic
        )
        self.agent = QLearningAgent(self.environment)
        print(f"✅ AI prepared: agent={self.agent is not None}")

    def train_ai(self, episodes: int = 200):
        if self.agent is None:
            raise RuntimeError("AI Environment is not initialized.")
        start_time = time.time()
        history = self.agent.train(episodes)
        execution_time = time.time() - start_time
        return {
            "episodes": episodes,
            "execution_time": execution_time,
            "reward_history": history
        }

    def bfs(self, start: int, goal: int) -> List[int]:
        try:
            return nx.shortest_path(self.graph, start, goal)
        except Exception:
            return []

    def dijkstra(self, start: int, goal: int) -> List[int]:
        try:
            return nx.shortest_path(self.graph, start, goal, weight="length")
        except Exception:
            return []

    def astar(self, start: int, goal: int) -> List[int]:
        try:
            return nx.astar_path(self.graph, start, goal, weight="length")
        except Exception:
            return []

    def q_learning_route(self, start: int, goal: int) -> List[int]:
        if self.agent is None:
            print("🔄 Preparing AI for Q-Learning...")
            self.prepare_ai(start, goal)

        if not self.agent.is_ready():
            print("🔄 Training Q-Learning agent (this may take a moment)...")
            self.agent.train(episodes=200)

        route = self.agent.get_best_route(start, goal)

        if not route or len(route) < 2:
            print("⚠️ Q-Learning failed, falling back to Dijkstra")
            route = self.dijkstra(start, goal)

        return route

    def compare_routes(self, start: int, goal: int) -> Dict:
        results = {}
        algorithms = {
            "BFS": self.bfs,
            "Dijkstra": self.dijkstra,
            "A*": self.astar,
            "Q-Learning": self.q_learning_route
        }
        for name, algorithm in algorithms.items():
            start_time = time.time()
            try:
                route = algorithm(start, goal)
                duration = time.time() - start_time
                if route:
                    results[name] = {
                        "route": route,
                        "execution_time": duration,
                        "status": "success",
                        "length": self.calculate_route_length(route),
                        "travel_time": self.calculate_travel_time(route),
                        "cost": self.calculate_route_cost(route)
                    }
                else:
                    results[name] = {
                        "route": [],
                        "execution_time": duration,
                        "status": "no_path",
                        "length": 0,
                        "travel_time": 0,
                        "cost": 0
                    }
            except Exception as error:
                results[name] = {
                    "route": [],
                    "execution_time": 0,
                    "status": str(error),
                    "length": 0,
                    "travel_time": 0,
                    "cost": 0
                }
        return results

    def get_best_route(self, start: int, goal: int) -> List[int]:
        routes = self.compare_routes(start, goal)
        best_algorithm = None
        best_score = float("-inf")
        for name, data in routes.items():
            if data["status"] != "success":
                continue
            route = data["route"]
            if not route:
                continue
            score = -len(route)
            if score > best_score:
                best_score = score
                best_algorithm = name
        if best_algorithm:
            return routes[best_algorithm]["route"]
        return []

    def calculate_route_length(self, route: List[int]) -> float:
        total_length = 0.0
        for index in range(len(route) - 1):
            current = route[index]
            next_node = route[index + 1]
            edge = self._edge_data(current, next_node)
            if edge:
                total_length += edge.get("length", 0)
        return total_length

    def calculate_travel_time(self, route: List[int]) -> float:
        total_time = 0.0
        for index in range(len(route) - 1):
            current = route[index]
            next_node = route[index + 1]
            edge = self._edge_data(current, next_node)
            if edge:
                total_time += self.traffic.travel_time(edge)
        return total_time

    def calculate_route_cost(self, route: List[int]) -> float:
        length = self.calculate_route_length(route)
        travel_time = self.calculate_travel_time(route)
        return length + travel_time * 10

    def analyze_route(self, route: List[int], algorithm_name: str) -> Dict:
        return {
            "algorithm": algorithm_name,
            "route": route,
            "length": self.calculate_route_length(route),
            "travel_time": self.calculate_travel_time(route),
            "cost": self.calculate_route_cost(route)
        }

    def analyze_all_routes(self, start: int, goal: int) -> List[Dict]:
        routes = self.compare_routes(start, goal)
        analysis = []
        for name, data in routes.items():
            if data["status"] != "success":
                continue
            result = self.analyze_route(data["route"], name)
            result["execution_time"] = data["execution_time"]
            analysis.append(result)
        return analysis



    def get_route_coordinates(self, route: List[int]) -> List[Tuple[float, float]]:

        if not route:
            return []

        if len(route) == 1:
            try:
                node = route[0]
                return [(self.graph.nodes[node]["y"], self.graph.nodes[node]["x"])]
            except KeyError:
                return []

        coordinates = []

        try:
            first_node = route[0]
            coordinates.append(
                (self.graph.nodes[first_node]["y"], self.graph.nodes[first_node]["x"])
            )
        except KeyError:
            pass

        for index in range(len(route) - 1):
            current = route[index]
            next_node = route[index + 1]
            coordinates.extend(self.get_edge_coordinates(current, next_node)[1:])

        return coordinates

    def get_edge_coordinates(self, node1: int, node2: int) -> List[Tuple[float, float]]:

        try:
            point1 = (self.graph.nodes[node1]["y"], self.graph.nodes[node1]["x"])
            point2 = (self.graph.nodes[node2]["y"], self.graph.nodes[node2]["x"])
        except KeyError:
            return []

        edge = self._edge_data(node1, node2)

        if not edge:
            return [point1, point2]

        geometry = edge.get("geometry")

        if geometry is None:
            return [point1, point2]

        lons, lats = geometry.xy
        points = list(zip(lats, lons))

        if points and self._distance(points[0], point1) > self._distance(points[-1], point1):
            points.reverse()

        return points

    def get_alternative_routes(self, start: int, goal: int, count: int = 3) -> List[List[int]]:
        routes = []
        try:
            paths = nx.shortest_simple_paths(self.graph, start, goal, weight="length")
            for index, path in enumerate(paths):
                if index >= count:
                    break
                routes.append(path)
        except Exception:
            pass
        return routes

    def route_summary(self, route: List[int]) -> Dict:
        return {
            "nodes": len(route),
            "length": self.calculate_route_length(route),
            "travel_time": self.calculate_travel_time(route),
            "cost": self.calculate_route_cost(route),
            "coordinates": self.get_route_coordinates(route)
        }

    def get_all_routes(self, start: int, goal: int) -> Dict:
        return self.compare_routes(start, goal)

    def get_traffic_color_for_edge(self, node1: int, node2: int) -> str:
        edge = self._edge_data(node1, node2)
        if edge:
            info = self.traffic.edge_info(edge)
            return info.color
        return "#00d4ff"

    def get_traffic_status_for_edge(self, node1: int, node2: int) -> str:
        edge = self._edge_data(node1, node2)
        if edge:
            return self.traffic.get_traffic_status(edge)
        return "🟢 Smooth"