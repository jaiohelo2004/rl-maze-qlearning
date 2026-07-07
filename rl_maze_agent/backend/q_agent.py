"""
The Q-learning agent.

Core idea: keep a table of "how good is this action, in this state"
estimates, and update it after every move using the reward actually
received. Over many episodes, these estimates converge toward accurate
values, and the agent's behavior (picking the highest-valued action)
becomes an efficient path to the goal.

No RL library is used here — the table, the update rule, and the
exploration strategy are all implemented directly.
"""
import random
from collections import defaultdict
from environment import MazeEnv, ACTIONS


class QLearningAgent:
    def __init__(
        self,
        actions=ACTIONS,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9,
        epsilon_start: float = 1.0,
        epsilon_min: float = 0.05,
        epsilon_decay: float = 0.995,
    ):
        self.actions = actions
        self.lr = learning_rate            # how much each update shifts the Q-value
        self.gamma = discount_factor        # how much future rewards matter vs immediate ones
        self.epsilon = epsilon_start        # current exploration rate
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay

        # Q[state][action] = estimated value. defaultdict so any new state
        # automatically starts with all-zero estimates for each action.
        self.q_table = defaultdict(lambda: {a: 0.0 for a in self.actions})

    def choose_action(self, state) -> str:
        """
        Epsilon-greedy action selection:
        - With probability `epsilon`, pick a random action (EXPLORE) —
          this is how the agent discovers new, possibly better paths.
        - Otherwise, pick the action with the highest known Q-value
          (EXPLOIT) — this is the agent using what it's already learned.
        """
        if random.random() < self.epsilon:
            return random.choice(self.actions)
        else:
            q_values = self.q_table[state]
            max_q = max(q_values.values())
            # If multiple actions tie for the max, pick randomly among
            # them rather than always favoring the first — avoids the
            # agent getting stuck in a biased pattern early on.
            best_actions = [a for a, q in q_values.items() if q == max_q]
            return random.choice(best_actions)

    def update(self, state, action, reward, next_state, done):
        """
        The Q-learning update rule (a form of the Bellman equation):

            new_value = old_value + lr * (target - old_value)

        where:
            target = reward + gamma * (best possible value from next_state)
            (if the episode just ended, there's no "next state" to
             consider, so target is just the reward itself)

        In plain terms: nudge this action's value toward "what actually
        happened," blending in a bit of "how good things looked
        afterward" — not just the immediate reward, but a discounted
        estimate of everything that could follow.
        """
        old_value = self.q_table[state][action]

        if done:
            target = reward
        else:
            best_next_value = max(self.q_table[next_state].values())
            target = reward + self.gamma * best_next_value

        new_value = old_value + self.lr * (target - old_value)
        self.q_table[state][action] = new_value

    def decay_epsilon(self):
        """Gradually reduce exploration over time — early episodes
        should explore a lot, later episodes should mostly exploit what's
        been learned."""
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)


def train(
    env: MazeEnv,
    agent: QLearningAgent,
    num_episodes: int = 500,
    max_steps: int = 200,
    record_episodes: set = None,
):
    """
    Run training for `num_episodes` episodes. Returns a list of
    per-episode stats — useful for plotting the learning curve.

    If `record_episodes` is given (a set of episode numbers), the full
    step-by-step path taken in those specific episodes is also recorded,
    so a frontend can animate "here's what episode 0 looked like vs.
    episode 490" to show the learning progress visually.
    """
    history = []
    recorded_paths = {}
    record_episodes = record_episodes or set()

    for episode in range(num_episodes):
        state = env.reset()
        total_reward = 0
        steps = 0
        done = False

        should_record = episode in record_episodes
        path = [state] if should_record else None

        while not done and steps < max_steps:
            action = agent.choose_action(state)
            next_state, reward, done = env.step(action)
            agent.update(state, action, reward, next_state, done)

            state = next_state
            total_reward += reward
            steps += 1

            if should_record:
                path.append(state)

        if should_record:
            recorded_paths[episode] = path

        agent.decay_epsilon()
        history.append({
            "episode": episode,
            "total_reward": total_reward,
            "steps": steps,
            "epsilon": agent.epsilon,
        })

    return history, recorded_paths


if __name__ == "__main__":
    env = MazeEnv(8, 8, seed=42)
    agent = QLearningAgent()

    history, recorded_paths = train(env, agent, num_episodes=500, record_episodes={0, 250, 499})

    # Print progress every 50 episodes to see the learning trend
    print("Episode | Total Reward | Steps Taken | Epsilon")
    for h in history:
        if h["episode"] % 50 == 0:
            print(f"{h['episode']:7d} | {h['total_reward']:13.1f} | {h['steps']:11d} | {h['epsilon']:.3f}")

    print()
    print(f"Final episode: reward={history[-1]['total_reward']}, steps={history[-1]['steps']}")
