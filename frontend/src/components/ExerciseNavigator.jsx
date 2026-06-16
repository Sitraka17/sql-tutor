import React, { useState, useEffect } from 'react'
import { ChevronDown, Check, Circle } from 'lucide-react'

const TIER_ICONS = {
  Analyst: '🔵',
  Associate: '🟠',
  Quant: '🔴'
}

const TIER_COLORS = {
  Analyst: 'text-cyan-400',
  Associate: 'text-yellow-400',
  Quant: 'text-red-400'
}

export default function ExerciseNavigator({ exercises, selectedExercise, onSelect }) {
  const [expandedModules, setExpandedModules] = useState({})

  useEffect(() => {
    // Expand all modules by default
    const expanded = {}
    for (const module in exercises) {
      expanded[module] = true
    }
    setExpandedModules(expanded)
  }, [exercises])

  const toggleModule = (module) => {
    setExpandedModules(prev => ({
      ...prev,
      [module]: !prev[module]
    }))
  }

  return (
    <div className="space-y-2 p-4">
      {Object.entries(exercises).map(([module, moduleExercises]) => (
        <div key={module}>
          <button
            onClick={() => toggleModule(module)}
            className="w-full flex items-center gap-2 text-sm font-semibold text-slate-300 hover:text-slate-100 transition p-2 rounded hover:bg-slate-800"
          >
            <ChevronDown
              className={`w-4 h-4 transition ${expandedModules[module] ? '' : '-rotate-90'}`}
            />
            <span className="truncate">{module}</span>
          </button>

          {expandedModules[module] && (
            <div className="space-y-1 ml-2 mt-1">
              {moduleExercises.map(ex => (
                <button
                  key={ex.id}
                  onClick={() => onSelect(ex.id)}
                  className={`w-full text-left px-3 py-2 rounded text-sm transition flex items-center gap-2 ${
                    selectedExercise === ex.id
                      ? 'bg-cyan-900 bg-opacity-50 border border-cyan-700 text-cyan-100'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
                  }`}
                >
                  {ex.completed ? (
                    <Check className="w-4 h-4 text-green-400" />
                  ) : (
                    <Circle className="w-4 h-4" />
                  )}
                  <span className={TIER_COLORS[ex.tier]}>{TIER_ICONS[ex.tier]}</span>
                  <span className="truncate flex-1">{ex.title}</span>
                </button>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
