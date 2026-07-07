# RL Maze Agent — Q-Learning Visualizer

Watch an agent learn to solve a randomly generated maze from scratch,
using Q-learning — no path-finding algorithm (BFS/A*) is hardcoded
anywhere. The agent starts knowing nothing and improves purely through
trial, error, and reward.

## How it works

1. **Maze generation** — a random, always-solvable maze is generated
   using recursive backtracking (a randomized depth-first search).
2. **Environment** — the agent can move N/S/E/W. Hitting a wall gives a
   small penalty, reaching the goal gives a large reward, every other
   move gives a tiny penalty (encourages efficiency).
3. **Q-learning agent** — keeps a table estimating "how good is this
   action, in this state" and updates it after every move using the
   Bellman equation. Uses epsilon-greedy exploration: mostly random
   moves early in training, gradually shifting to confident,
   learned behavior.
4. **Training** — runs for however many episodes you configure. Reward
   per episode is tracked throughout (this is the learning curve you
   see in the graph).

## Project structure

```
rl_maze_agent/
├── backend/
│   ├── maze.py          # procedural maze generation
│   ├── environment.py    # agent movement, walls, rewards
│   ├── q_agent.py         # Q-table, epsilon-greedy, Bellman update, training loop
│   ├── app.py             # Flask API — POST /api/train
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx         # main UI — training controls, episode playback
    │   ├── MazeGrid.jsx     # renders maze walls + animated agent
    │   ├── RewardChart.jsx   # reward-per-episode learning curve (recharts)
    │   └── App.css
    └── package.json
```

## Running it locally

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Runs on `http://localhost:5001`. Test it:
```bash
curl http://localhost:5001/api/health
```

### 2. Frontend

In a **new terminal**:

```bash
cd frontend
npm install
npm run dev
```

Open the printed local URL (typically `http://localhost:5173`).

## Using the app

1. Set maze width, height, and number of training episodes
2. Click **Train agent** — this runs the full training synchronously on
   the backend (typically a few seconds even for a few thousand episodes)
3. Use the **episode chips** (#0, #50, #125, ...) to jump between sample
   points across training — compare how the agent moved early on
   (mostly wandering) vs. late in training (direct, efficient path)
4. Use **Play/Pause** or the scrub bar to animate the agent moving
   through the maze for the selected episode
5. The **learning curve** on the right shows reward per episode across
   the entire training run — it should trend from negative (early,
   lots of wall bumps and timeouts) to positive and stable (late,
   efficient pathing)

## Key implementation details worth knowing

- **No RL library used** — the Q-table, the update rule, and the
  exploration strategy are all implemented directly in `q_agent.py`.
  This is a deliberate choice to demonstrate understanding of the
  underlying mechanics, not just calling `gymnasium`/`stable-baselines3`.
- **Training runs fully server-side before responding** — rather than
  streaming live updates step-by-step (which would need WebSockets/SSE),
  the backend runs the complete training run and returns full results
  in one response, including recorded step-by-step paths for a spread
  of sample episodes (early, middle, late) so the frontend can animate
  a clear "before vs after" comparison.
- **Reward shaping** — three reward values were deliberately tuned:
  goal reward (+100), wall bump penalty (-5), and per-step penalty (-1).
  The per-step penalty is what teaches the agent to prefer efficient
  paths, not just any path that eventually reaches the goal.

## Possible future improvements

- Stream training progress live via WebSockets instead of running
  the full batch synchronously
- Add a heatmap overlay showing the learned Q-values for each cell
  (which directions the agent considers "good" from any given cell)
- Experiment with different reward shaping and let the user compare
  results side by side
- Add other RL algorithms (SARSA, or a simple neural-network-based
  approach) as a comparison mode
