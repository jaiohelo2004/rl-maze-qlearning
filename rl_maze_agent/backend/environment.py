"""
The environment: wraps a Maze with agent position, defines the actions
available, and returns rewards after each move. This is the piece the
Q-learning agent will interact with — it doesn't know anything about
Q-learning itself, it just responds to actions.
"""
from maze import Maze, DIRECTIONS

ACTIONS = ["N", "S", "E", "W"]

# Reward values — tuned to encourage reaching the goal quickly while
# discouraging wall bumps, without making wall bumps so punishing that
# the agent becomes overly cautious and never explores.
REWARD_GOAL = 100
REWARD_WALL_BUMP = -5
REWARD_STEP = -1  # small penalty per move, to encourage efficiency


class MazeEnv:
    def __init__(self, width: int = 8, height: int = 8, seed: int = None):
        self.width = width
        self.height = height
        self.maze = Maze(width, height, seed=seed)
        self.start = (0, 0)
        self.goal = (width - 1, height - 1)
        self.agent_pos = self.start

    def reset(self):
        """Move the agent back to the start. Call this at the beginning
        of every training episode."""
        self.agent_pos = self.start
        return self.agent_pos

    def step(self, action: str):
        """
        Attempt to move the agent in `action` direction.

        Returns:
            new_state: (x, y) tuple — the agent's position after the move
                       (unchanged if the move was blocked by a wall)
            reward: float
            done: bool — True if the agent reached the goal
        """
        if action not in ACTIONS:
            raise ValueError(f"Invalid action: {action}")

        x, y = self.agent_pos

        if self.maze.can_move(x, y, action):
            dx, dy = DIRECTIONS[action]
            new_pos = (x + dx, y + dy)
            self.agent_pos = new_pos

            if new_pos == self.goal:
                return new_pos, REWARD_GOAL, True
            else:
                return new_pos, REWARD_STEP, False
        else:
            # Blocked by a wall — agent stays in place, gets penalized
            return self.agent_pos, REWARD_WALL_BUMP, False

    def render(self):
        return self.maze.to_ascii(agent_pos=self.agent_pos, goal_pos=self.goal)


if __name__ == "__main__":
    # Quick manual test: take a few random-ish steps and watch the
    # agent move / bump walls / get rewards.
    import random

    env = MazeEnv(6, 6, seed=1)
    print("Initial maze:")
    print(env.render())
    print()

    for i in range(5):
        action = random.choice(ACTIONS)
        new_state, reward, done = env.step(action)
        print(f"Step {i+1}: action={action}, new_pos={new_state}, reward={reward}, done={done}")

    print()
    print("Maze after moves:")
    print(env.render())
