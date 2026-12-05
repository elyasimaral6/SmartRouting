import networkx as nx
from typing import Dict, Any, List, Optional, Tuple, Set
from ai.traffic import TrafficModel
from ai.reward import RewardCalculator


class RoutingEnvironment:


    def __init__(
        self,
        graph: nx.MultiDiGraph,
        start_node: int,
        goal_node: int,
        traffic_model: TrafficModel
    ) -> None:
        self._full_graph = graph
        self._traffic = traffic_model
        self._reward_calculator = RewardCalculator(traffic_model)

        self._start_node = start_node
        self._goal_node = goal_node
        self._current_node = start_node
        self._visited_nodes: Set[int] = set()
        self._steps = 0
        self._max_steps = 300
        self._done = False
        self._path: List[int] = []


        self._subgraph = self._full_graph
        print(f"✅ Environment initialized: start={start_node}, goal={goal_node}")

    def reset(self) -> int:

        self._current_node = self._start_node
        self._visited_nodes = {self._start_node}
        self._steps = 0
        self._done = False
        self._path = [self._start_node]
        return self._current_node

    def get_actions(self, state: Optional[int] = None) -> List[int]:

        if state is None:
            state = self._current_node

        if state not in self._subgraph:
            return []

        return list(self._subgraph.successors(state))

    def get_edge_data(self, source: int, target: int) -> Optional[Dict[str, Any]]:

        try:
            edges = self._subgraph.get_edge_data(source, target)
            if edges is None:
                return None
            if isinstance(edges, dict):
                first_key = next(iter(edges), None)
                if first_key is not None:
                    return edges[first_key]
                return edges
            return edges
        except Exception:
            return None

    def step(self, action: int) -> Tuple[int, float, bool, Dict[str, Any]]:

        if self._done:
            return self._current_node, 0.0, True, {"reason": "already_done"}

        # Validate action
        valid_actions = self.get_actions()
        if action not in valid_actions:
            self._done = True
            reward = self._reward_calculator.invalid_move()
            return self._current_node, reward, True, {"reason": "invalid_action"}

        previous_node = self._current_node
        self._current_node = action
        self._steps += 1
        self._path.append(action)


        is_loop = action in self._visited_nodes
        self._visited_nodes.add(action)


        reached_goal = (action == self._goal_node)


        edge_data = self.get_edge_data(previous_node, action)


        reward = self._reward_calculator.calculate(
            edge=edge_data,
            reached_goal=reached_goal,
            repeated=is_loop,
            invalid=False
        )


        if reached_goal:
            self._done = True
        elif self._steps >= self._max_steps:
            self._done = True

        return action, reward, self._done, {
            "reached_goal": reached_goal,
            "loop": is_loop,
            "steps": self._steps
        }

    def is_terminal(self) -> bool:
        return self._done

    def get_route(self) -> List[int]:
        return self._path.copy()