import React from 'react'

export default function ProgressBar({ progress }) {
  return (
    <div className="text-right">
      <div className="text-sm mb-2">
        <div className="text-slate-300 font-semibold">
          {progress.completed_count} / {progress.total_exercises} Complete
        </div>
        <div className="text-xs text-slate-400">
          Score: {progress.total_score} / 180 pts
        </div>
      </div>

      <div className="w-48 h-2 bg-slate-800 rounded-full overflow-hidden border border-slate-700">
        <div
          className="h-full bg-gradient-to-r from-cyan-500 to-cyan-400 transition-all duration-300"
          style={{
            width: `${(progress.completed_count / progress.total_exercises) * 100}%`
          }}
        />
      </div>

      {/* Module breakdown */}
      <div className="mt-4 grid grid-cols-2 gap-2 text-xs">
        {Object.entries(progress.modules).map(([module, data]) => (
          <div key={module} className="bg-slate-800 p-2 rounded border border-slate-700">
            <div className="text-slate-300 font-semibold truncate">{module.split('·')[0].trim()}</div>
            <div className="text-slate-400">
              {data.completed}/{data.total}
              <div className="w-full h-1 bg-slate-700 rounded mt-1 overflow-hidden">
                <div
                  className="h-full bg-cyan-500"
                  style={{ width: `${data.percentage}%` }}
                />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
