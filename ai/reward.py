class RewardCalculator:


    def __init__(self, traffic_manager):
        self.traffic = traffic_manager
        self.goal_reward = 1000
        self.step_penalty = -1
        self.dead_end_penalty = -150
        self.loop_penalty = -25

    def edge_reward(self, edge):

        if edge is None:
            return -10

        length = edge.get("length", 1)
        cost = self.traffic.edge_cost(edge)
        travel_time = self.traffic.travel_time(edge)
        traffic_info = self.traffic.edge_info(edge)

        reward = 0
        reward -= length / 100
        reward -= cost / 250
        reward -= travel_time * 1.5

        if traffic_info.level == "Smooth":
            reward += 12
        elif traffic_info.level == "Moderate":
            reward += 4
        else:
            reward -= 15

        return reward

    def final_reward(self):
        return self.goal_reward

    def invalid_move(self):
        return self.dead_end_penalty

    def repeated_state(self):
        return self.loop_penalty

    def normal_step(self):
        return self.step_penalty

    def calculate(self, edge, reached_goal=False, repeated=False, invalid=False):
        if invalid:
            return self.invalid_move()

        reward = self.normal_step()

        if edge is not None:
            reward += self.edge_reward(edge)

        if repeated:
            reward += self.repeated_state()

        if reached_goal:
            reward += self.final_reward()

        return reward