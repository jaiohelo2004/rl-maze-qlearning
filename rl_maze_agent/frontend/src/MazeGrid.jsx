import { useMemo } from 'react'

const CELL_SIZE = 44

/**
 * Renders the maze as an SVG grid. Walls are drawn based on which
 * sides of each cell are OPEN (from the backend) — a wall is drawn
 * wherever a side is NOT open.
 */
function MazeGrid({ maze, agentPos, goalPos }) {
  const width = maze.width * CELL_SIZE
  const height = maze.height * CELL_SIZE

  const wallLines = useMemo(() => {
    const lines = []
    for (const cell of maze.cells) {
      const { x, y, open_north, open_south, open_east, open_west } = cell
      const px = x * CELL_SIZE
      const py = y * CELL_SIZE

      // Only draw north/west walls per-cell to avoid double-drawing
      // shared walls between adjacent cells (each interior wall is
      // shared by two cells, so we only need one of them to draw it).
      if (!open_north) {
        lines.push({ x1: px, y1: py, x2: px + CELL_SIZE, y2: py, key: `n-${x}-${y}` })
      }
      if (!open_west) {
        lines.push({ x1: px, y1: py, x2: px, y2: py + CELL_SIZE, key: `w-${x}-${y}` })
      }
      // Draw south/east walls only on the outer boundary (interior
      // ones are already covered by the neighbor's north/west wall).
      if (!open_south && y === maze.height - 1) {
        lines.push({ x1: px, y1: py + CELL_SIZE, x2: px + CELL_SIZE, y2: py + CELL_SIZE, key: `s-${x}-${y}` })
      }
      if (!open_east && x === maze.width - 1) {
        lines.push({ x1: px + CELL_SIZE, y1: py, x2: px + CELL_SIZE, y2: py + CELL_SIZE, key: `e-${x}-${y}` })
      }
    }
    return lines
  }, [maze])

  const agentCx = agentPos.x * CELL_SIZE + CELL_SIZE / 2
  const agentCy = agentPos.y * CELL_SIZE + CELL_SIZE / 2
  const goalCx = goalPos.x * CELL_SIZE + CELL_SIZE / 2
  const goalCy = goalPos.y * CELL_SIZE + CELL_SIZE / 2

  return (
    <svg
      className="maze-grid"
      width={width + 2}
      height={height + 2}
      viewBox={`-1 -1 ${width + 2} ${height + 2}`}
    >
      {/* Outer border */}
      <rect x="0" y="0" width={width} height={height} className="maze-border" />

      {/* Goal marker (drawn first, so agent renders on top if overlapping) */}
      <rect
        x={goalCx - CELL_SIZE / 2 + 6}
        y={goalCy - CELL_SIZE / 2 + 6}
        width={CELL_SIZE - 12}
        height={CELL_SIZE - 12}
        rx="6"
        className="goal-marker"
      />

      {/* Walls */}
      {wallLines.map((line) => (
        <line
          key={line.key}
          x1={line.x1}
          y1={line.y1}
          x2={line.x2}
          y2={line.y2}
          className="wall-line"
        />
      ))}

      {/* Agent */}
      <circle
        cx={agentCx}
        cy={agentCy}
        r={CELL_SIZE / 2 - 10}
        className="agent-marker"
        style={{ transition: 'cx 0.15s linear, cy 0.15s linear' }}
      />
    </svg>
  )
}

export default MazeGrid
