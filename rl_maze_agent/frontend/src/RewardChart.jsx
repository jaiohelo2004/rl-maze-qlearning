import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts'

/**
 * Shows total reward per episode over the course of training — the
 * visual proof that learning happened. Early episodes should be low/
 * negative (lots of wall bumps, timeouts); later episodes should trend
 * upward and stabilize as the agent converges on an efficient path.
 */
function RewardChart({ history, currentEpisode }) {
  // Downsample for rendering performance if there are many episodes —
  // no need to plot every single point for a smooth-looking curve.
  const maxPoints = 300
  const step = Math.max(1, Math.floor(history.length / maxPoints))
  const data = history.filter((_, i) => i % step === 0)

  return (
    <div className="reward-chart">
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: -16 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--grid-line)" />
          <XAxis
            dataKey="episode"
            stroke="var(--text-dim)"
            tick={{ fontSize: 11, fill: 'var(--text-dim)' }}
            label={{ value: 'Episode', position: 'insideBottom', offset: -2, fill: 'var(--text-dim)', fontSize: 11 }}
          />
          <YAxis
            stroke="var(--text-dim)"
            tick={{ fontSize: 11, fill: 'var(--text-dim)' }}
          />
          <Tooltip
            contentStyle={{ background: 'var(--panel-bg)', border: '1px solid var(--border-line)', borderRadius: 6, fontSize: 12 }}
            labelStyle={{ color: 'var(--text-main)' }}
          />
          <ReferenceLine y={0} stroke="var(--text-dim)" strokeDasharray="2 2" />
          <Line
            type="monotone"
            dataKey="total_reward"
            stroke="var(--accent)"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
          />
          {currentEpisode != null && (
            <ReferenceLine x={currentEpisode} stroke="var(--accent-2)" strokeWidth={1.5} />
          )}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

export default RewardChart
