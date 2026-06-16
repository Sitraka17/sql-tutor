import React, { useState, useEffect } from 'react'
import { Play, Lightbulb, Eye, RotateCcw } from 'lucide-react'
import Editor from '@monaco-editor/react'

export default function EditorPanel({ exerciseId, studentName, onSubmitSuccess }) {
  const [exercise, setExercise] = useState(null)
  const [query, setQuery] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const [showSolution, setShowSolution] = useState(false)
  const [showHint, setShowHint] = useState(false)
  const [activeTab, setActiveTab] = useState('description')

  useEffect(() => {
    if (exerciseId) {
      fetchExerciseDetail()
    }
  }, [exerciseId])

  const fetchExerciseDetail = async () => {
    try {
      const res = await fetch(`/api/exercises/${exerciseId}?student_name=${studentName}`)
      const data = await res.json()
      setExercise(data)
      setQuery('')
      setResult(null)
      setError(null)
      setShowSolution(false)
      setShowHint(false)
    } catch (err) {
      console.error('Error fetching exercise:', err)
    }
  }

  const handleExecute = async () => {
    if (!query.trim()) return
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const res = await fetch('/api/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          exercise_id: exerciseId,
          student_name: studentName,
          query
        })
      })
      const data = await res.json()
      
      if (data.success) {
        setResult(data)
      } else {
        setError(data.error)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async () => {
    if (!query.trim()) return
    setLoading(true)
    setError(null)

    try {
      const res = await fetch('/api/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          exercise_id: exerciseId,
          student_name: studentName,
          query
        })
      })
      const data = await res.json()
      
      if (data.passed) {
        setResult({
          success: true,
          feedback: '✅ ' + data.feedback,
          passed: true
        })
        onSubmitSuccess()
      } else {
        setError('❌ ' + data.feedback)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (!exercise) {
    return <div className="text-slate-300">Loading exercise...</div>
  }

  return (
    <div className="flex flex-col h-full bg-slate-900 rounded-lg border border-slate-700 overflow-hidden">
      {/* Exercise Header */}
      <div className="bg-slate-800 border-b border-slate-700 p-4">
        <div className="flex items-center gap-3 mb-3">
          <span className="text-2xl">{exercise.tier === 'Analyst' ? '🔵' : exercise.tier === 'Associate' ? '🟠' : '🔴'}</span>
          <div className="flex-1">
            <h2 className="text-lg font-bold text-slate-50">{exercise.title}</h2>
            <p className="text-sm text-slate-400">{exercise.topic}</p>
          </div>
          {exercise.completed && <span className="text-green-400 font-semibold">✓ Completed</span>}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-slate-700 bg-slate-800">
        {['description', 'theory'].map(tab => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`flex-1 px-4 py-2 text-sm font-medium transition ${
              activeTab === tab
                ? 'text-cyan-400 border-b-2 border-cyan-400'
                : 'text-slate-400 hover:text-slate-300'
            }`}
          >
            {tab === 'description' ? '📋 Task' : '📖 Theory'}
          </button>
        ))}
      </div>

      {/* Content Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {activeTab === 'description' ? (
          <div className="space-y-4 text-sm text-slate-300">
            <div>
              <h3 className="font-semibold text-slate-100 mb-2">Description</h3>
              <p className="whitespace-pre-wrap">{exercise.description}</p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-100 mb-2">Learning Objective</h3>
              <p>{exercise.learning_objective}</p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-100 mb-2">Schema Hint</h3>
              <pre className="bg-slate-800 p-3 rounded border border-slate-700 text-xs overflow-x-auto">
                {exercise.schema_hint}
              </pre>
            </div>
          </div>
        ) : (
          <div className="space-y-4 text-sm text-slate-300">
            <div>
              <h3 className="font-semibold text-slate-100 mb-2">Financial Context</h3>
              <p className="whitespace-pre-wrap">{exercise.finance_context}</p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-100 mb-2">Career Relevance</h3>
              <p className="whitespace-pre-wrap">{exercise.career_relevance}</p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-100 mb-2">Common Mistakes</h3>
              <p className="whitespace-pre-wrap">{exercise.common_mistake}</p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-100 mb-2">Key Takeaway</h3>
              <p className="whitespace-pre-wrap">{exercise.key_takeaway}</p>
            </div>
          </div>
        )}
      </div>

      {/* SQL Editor */}
      <div className="border-t border-slate-700">
        <div className="h-40 bg-slate-800 border-b border-slate-700">
          <Editor
            defaultLanguage="sql"
            value={query}
            onChange={(val) => setQuery(val || '')}
            theme="vs-dark"
            options={{
              minimap: { enabled: false },
              fontSize: 12,
              wordWrap: 'on',
              lineNumbers: 'on',
              scrollBeyondLastLine: false
            }}
          />
        </div>
      </div>

      {/* Action Buttons */}
      <div className="bg-slate-800 border-t border-slate-700 px-4 py-3 flex gap-2 flex-wrap">
        <button
          onClick={handleExecute}
          disabled={loading || !query.trim()}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed px-4 py-2 rounded text-sm font-medium text-white transition"
        >
          <Play className="w-4 h-4" />
          Execute (F5)
        </button>
        <button
          onClick={handleSubmit}
          disabled={loading || !query.trim() || exercise.completed}
          className="flex items-center gap-2 bg-green-600 hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed px-4 py-2 rounded text-sm font-medium text-white transition"
        >
          Submit for Grading
        </button>
        <button
          onClick={() => setShowHint(!showHint)}
          className="flex items-center gap-2 bg-amber-600 hover:bg-amber-700 px-4 py-2 rounded text-sm font-medium text-white transition"
        >
          <Lightbulb className="w-4 h-4" />
          Hint (F1)
        </button>
        <button
          onClick={() => setShowSolution(!showSolution)}
          className="flex items-center gap-2 bg-purple-600 hover:bg-purple-700 px-4 py-2 rounded text-sm font-medium text-white transition"
        >
          <Eye className="w-4 h-4" />
          Solution (F2)
        </button>
        <button
          onClick={() => setQuery('')}
          className="flex items-center gap-2 bg-slate-700 hover:bg-slate-600 px-4 py-2 rounded text-sm font-medium text-slate-100 transition"
        >
          <RotateCcw className="w-4 h-4" />
          Clear
        </button>
      </div>

      {/* Results */}
      {(result || error) && (
        <div className="bg-slate-800 border-t border-slate-700 p-4 max-h-40 overflow-y-auto">
          {result?.passed && (
            <div className="text-green-400 font-semibold mb-2">{result.feedback}</div>
          )}
          {error && (
            <div className="text-red-400 font-semibold mb-2">{error}</div>
          )}
          {result?.rows && (
            <div className="text-sm text-slate-300">
              <div className="font-semibold mb-2">Results ({result.row_count} rows)</div>
              <div className="overflow-x-auto">
                <table className="result-table min-w-full">
                  <thead>
                    <tr>
                      {result.columns.map(col => (
                        <th key={col} className="text-left px-2 py-1 bg-slate-700">{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {result.rows.slice(0, 5).map((row, i) => (
                      <tr key={i} className="border-t border-slate-700">
                        {result.columns.map(col => (
                          <td key={col} className="px-2 py-1 text-xs">{String(row[col]).slice(0, 30)}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
