import random
from typing import Dict, List, Optional, Any
from ai.environment import RoutingEnvironment


class QLearningAgent:

    def __init__(self, environment: RoutingEnvironment) -> None:
        self._env = environment
        self._learning_rate = 0.85
        self._discount_factor = 0.95
        self._epsilon = 0.40
        self._epsilon_decay = 0.995
        self._min_epsilon = 0.01
        self._max_episodes = 500
        self._max_steps = 1000

        self._q_table: Dict[int, Dict[int, float]] = {}
        self._training_rewards: List[float] = []

        print("🤖 Agent initialized with optimized parameters")

    def _ensure_state(self, state: int) -> None:
        if state not in self._q_table:
            actions = self._env.get_actions(state)
            self._q_table[state] = {action: 0.0 for action in actions}

    def get_q_value(self, state: int, action: int) -> float:
        self._ensure_state(state)
        return self._q_table[state].get(action, 0.0)

    def set_q_value(self, state: int, action: int, value: float) -> None:
        self._ensure_state(state)
        self._q_table[state][action] = value

    def get_best_action(self, state: int) -> Optional[int]:
        self._ensure_state(state)
        actions = self._q_table[state]
        if not actions:
            return None
        return max(actions, key=actions.get)

    def get_max_future_q(self, state: int) -> float:
        self._ensure_state(state)
        actions = self._q_table[state]
        if not actions:
            return 0.0
        return max(actions.values())

    def choose_action(self, state: int) -> Optional[int]:
        actions = self._env.get_actions(state)
        if not actions:
            return None

        if random.random() < self._epsilon:
            return random.choice(actions)

        best = self.get_best_action(state)
        if best is None:
            return random.choice(actions) if actions else None
        return best

    def update_q_value(self, state: int, action: int, reward: float, next_state: int) -> float:
        current_q = self.get_q_value(state, action)
        future_q = self.get_max_future_q(next_state)

        new_q = current_q + self._learning_rate * (
            reward + self._discount_factor * future_q - current_q
        )

        self.set_q_value(state, action, new_q)
        return new_q

    def decay_exploration(self) -> None:
        self._epsilon *= self._epsilon_decay
        self._epsilon = max(self._epsilon, self._min_epsilon)

    def run_episode(self) -> float:
        state = self._env.reset()
        total_reward = 0.0
        steps = 0
        visited = {state}

        while not self._env.is_terminal():
            if steps >= self._max_steps:
                break

            action = self.choose_action(state)
            if action is None:
                break

            next_state, reward, done, info = self._env.step(action)
            self.update_q_value(state, action, reward, next_state)

            total_reward += reward
            state = next_state
            steps += 1
            visited.add(state)

            if done:
                break

        return total_reward

    def train(self, episodes: Optional[int] = None) -> List[float]:
        if episodes is None:
            episodes = self._max_episodes

        print(f"🚀 Training for {episodes} episodes...")
        print(f"   Max steps per episode: {self._max_steps}")
        self._training_rewards = []

        for episode in range(episodes):
            reward = self.run_episode()
            self._training_rewards.append(reward)
            self.decay_exploration()

            if (episode + 1) % 50 == 0:
                avg = sum(self._training_rewards[-50:]) / 50
                print(f"   Episode {episode + 1}/{episodes}: Avg Reward={avg:.2f}, ε={self._epsilon:.3f}")

        print(f"✅ Training completed! {len(self._q_table)} states in Q-Table")
        return self._training_rewards

    def get_best_route(self, start_node: int, goal_node: int) -> List[int]:

        route = [start_node]
        current = start_node
        visited = {start_node}
        max_steps = 1000

        for step in range(max_steps):
            if current == goal_node:
                break

            self._ensure_state(current)
            actions = self._q_table.get(current, {})


            available = {
                action: value
                for action, value in actions.items()
                if action not in visited
            }

            if not available:

                if actions:

                    all_actions = {
                        action: value - 1000 if action in visited else value
                        for action, value in actions.items()
                    }
                    if all_actions:
                        next_node = max(all_actions, key=all_actions.get)
                    else:
                        break
                else:
                    break
            else:
                next_node = max(available, key=available.get)

            route.append(next_node)
            visited.add(next_node)
            current = next_node


        if route[-1] != goal_node:
            print(f"⚠️ Q-Learning didn't reach goal, using Dijkstra fallback")
            try:
                import networkx as nx
                fallback_route = nx.shortest_path(
                    self._env._full_graph,
                    start_node,
                    goal_node,
                    weight="length"
                )
                return fallback_route
            except:
                return []

        return route

    def is_ready(self) -> bool:
        return len(self._q_table) > 0