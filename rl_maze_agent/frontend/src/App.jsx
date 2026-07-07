import { useState, useRef, useEffect } from 'react'
import MazeGrid from './MazeGrid'
import RewardChart from './RewardChart'
import './App.css'

const API_URL = 'http://localhost:5001/api/train'

function App() {
  const [config, setConfig] = useState({ width: 8, height: 8, num_episodes: 500 })
  const [status, setStatus] = useState('idle') // idle | training | ready | error
  const [error, setError] = useState('')
  const [result, setResult] = useState(null) // { maze, history, sample_episodes }

  const [sampleEpisodeNumbers, setSampleEpisodeNumbers] = useState([])
  const [selectedEpisode, setSelectedEpisode] = useState(null)
  const [pathIndex, setPathIndex] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)

  const playIntervalRef = useRef(null)

  const handleTrain = async (e) => {
    e.preventDefault()
    setStatus('training')
    setError('')
    setResult(null)
    setIsPlaying(false)

    try {
      const res = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config),
      })
      const data = await res.json()

      if (!res.ok) {
        setError(data.error || 'Training failed.')
        setStatus('error')
        return
      }

      const episodeNumbers = Object.keys(data.sample_episodes).map(Number).sort((a, b) => a - b)
      setResult(data)
      setSampleEpisodeNumbers(episodeNumbers)
      setSelectedEpisode(episodeNumbers[0])
      setPathIndex(0)
      setStatus('ready')
    } catch (err) {
      setError('Could not reach the server. Is the backend running?')
      setStatus('error')
    }
  }

  const currentPath = result && selectedEpisode != null
    ? result.sample_episodes[selectedEpisode]
    : null

  const currentPos = currentPath ? currentPath[Math.min(pathIndex, currentPath.length - 1)] : null

  // Playback loop: advance pathIndex on an interval while isPlaying
  useEffect(() => {
    if (isPlaying && currentPath) {
      playIntervalRef.current = setInterval(() => {
        setPathIndex((prev) => {
          if (prev >= currentPath.length - 1) {
            setIsPlaying(false)
            return prev
          }
          return prev + 1
        })
      }, 120)
    }
    return () => clearInterval(playIntervalRef.current)
  }, [isPlaying, currentPath])

  const handleSelectEpisode = (ep) => {
    setIsPlaying(false)
    setSelectedEpisode(ep)
    setPathIndex(0)
  }

  const handlePlayPause = () => {
    if (currentPath && pathIndex >= currentPath.length - 1) {
      setPathIndex(0)
    }
    setIsPlaying((p) => !p)
  }

  const currentHistoryEntry = result?.history.find((h) => h.episode === selectedEpisode)

  return (
    <div className="page">
      <header className="hero">
        <p className="eyebrow">Reinforcement Learning</p>
        <h1>Watch an agent learn to solve a maze</h1>
        <p className="subhead">
          No path-finding algorithm is hardcoded. The agent starts knowing nothing
          and learns purely through trial, error, and reward — implemented from scratch
          with Q-learning.
        </p>
      </header>

      <form className="control-panel" onSubmit={handleTrain}>
        <div className="control-row">
          <label>
            Width
            <input
              type="number" min="4" max="20"
              value={config.width}
              onChange={(e) => setConfig({ ...config, width: Number(e.target.value) })}
            />
          </label>
          <label>
            Height
            <input
              type="number" min="4" max="20"
              value={config.height}
              onChange={(e) => setConfig({ ...config, height: Number(e.target.value) })}
            />
          </label>
          <label>
            Episodes
            <input
              type="number" min="10" max="3000" step="10"
              value={config.num_episodes}
              onChange={(e) => setConfig({ ...config, num_episodes: Number(e.target.value) })}
            />
          </label>
          <button type="submit" disabled={status === 'training'}>
            {status === 'training' ? 'Training…' : 'Train agent'}
          </button>
        </div>
      </form>

      {status === 'error' && (
        <div className="error-note">
          <strong>Something went wrong.</strong>
          <span>{error}</span>
        </div>
      )}

      {status === 'ready' && result && (
        <div className="results">
          <div className="episode-picker">
            <span className="picker-label">Replay episode:</span>
            {sampleEpisodeNumbers.map((ep) => (
              <button
                key={ep}
                className={`episode-chip ${ep === selectedEpisode ? 'active' : ''}`}
                onClick={() => handleSelectEpisode(ep)}
                type="button"
              >
                #{ep}
              </button>
            ))}
          </div>

          <div className="main-grid">
            <div className="panel maze-panel">
              <div className="panel-header">
                <h2>Maze</h2>
                {currentHistoryEntry && (
                  <span className="episode-stats">
                    reward: {currentHistoryEntry.total_reward.toFixed(0)} · steps: {currentHistoryEntry.steps}
                  </span>
                )}
              </div>
              {currentPos && (
                <MazeGrid
                  maze={result.maze}
                  agentPos={currentPos}
                  goalPos={result.maze.goal}
                />
              )}
              <div className="playback-controls">
                <button type="button" onClick={handlePlayPause}>
                  {isPlaying ? 'Pause' : 'Play'}
                </button>
                <input
                  type="range"
                  min="0"
                  max={currentPath ? currentPath.length - 1 : 0}
                  value={pathIndex}
                  onChange={(e) => { setIsPlaying(false); setPathIndex(Number(e.target.value)) }}
                />
                <span className="step-counter">
                  step {pathIndex} / {currentPath ? currentPath.length - 1 : 0}
                </span>
              </div>
            </div>

            <div className="panel chart-panel">
              <div className="panel-header">
                <h2>Learning curve</h2>
                <span className="episode-stats">reward per episode</span>
              </div>
              <RewardChart history={result.history} currentEpisode={selectedEpisode} />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
