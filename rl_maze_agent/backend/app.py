"""
Flask API for the RL Maze Agent project.

Endpoint:
    POST /api/train
        body: { "width": 8, "height": 8, "seed": 42, "num_episodes": 500 }
        returns: maze layout, full reward history, and recorded
                 step-by-step paths for a few sample episodes (for
                 frontend animation of "before vs after" learning)
"""
from flask import Flask, request, jsonify
from flask_cors import CORS

from environment import MazeEnv
from q_agent import QLearningAgent, train

app = Flask(__name__)
CORS(app)


def serialize_maze(env: MazeEnv) -> dict:
    """Convert the maze's wall data into a JSON-friendly format."""
    cells = []
    for y in range(env.height):
        for x in range(env.width):
            walls = env.maze.grid[(x, y)]
            cells.append({
                "x": x,
                "y": y,
                "open_north": walls["N"],
                "open_south": walls["S"],
                "open_east": walls["E"],
                "open_west": walls["W"],
            })
    return {
        "width": env.width,
        "height": env.height,
        "start": {"x": env.start[0], "y": env.start[1]},
        "goal": {"x": env.goal[0], "y": env.goal[1]},
        "cells": cells,
    }


def pick_sample_episodes(num_episodes: int) -> set:
    """Pick a handful of episodes spread across training to record full
    paths for — early (mostly random), middle (improving), and late
    (converged) — so the frontend can show a clear before/after story."""
    if num_episodes <= 5:
        return set(range(num_episodes))

    fractions = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99]
    episodes = {min(num_episodes - 1, int(f * num_episodes)) for f in fractions}
    return episodes


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/train", methods=["POST"])
def train_endpoint():
    data = request.get_json(silent=True) or {}

    width = int(data.get("width", 8))
    height = int(data.get("height", 8))
    seed = data.get("seed", None)
    num_episodes = int(data.get("num_episodes", 500))

    # Guardrails to keep the request fast and the maze sane
    width = max(4, min(width, 20))
    height = max(4, min(height, 20))
    num_episodes = max(10, min(num_episodes, 3000))

    try:
        env = MazeEnv(width, height, seed=seed)
        agent = QLearningAgent()

        sample_episodes = pick_sample_episodes(num_episodes)
        history, recorded_paths = train(
            env, agent,
            num_episodes=num_episodes,
            record_episodes=sample_episodes,
        )

        return jsonify({
            "maze": serialize_maze(env),
            "history": history,
            "sample_episodes": {
                str(ep): [{"x": p[0], "y": p[1]} for p in path]
                for ep, path in recorded_paths.items()
            },
        }), 200

    except Exception as e:
        return jsonify({"error": f"Training failed: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
