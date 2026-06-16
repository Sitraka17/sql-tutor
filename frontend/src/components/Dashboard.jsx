import React, { useState, useEffect } from 'react'
import { Menu, LogOut, BookOpen } from 'lucide-react'
import ExerciseNavigator from './ExerciseNavigator'
import EditorPanel from './EditorPanel'
import SchemaExplorer from './SchemaExplorer'
import ProgressBar from './ProgressBar'

export default function Dashboard({ studentName, onLogout }) {
  const [exercises, setExercises] = useState({})
  const [selectedExercise, setSelectedExercise] = useState(null)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [progress, setProgress] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchExercises()
    fetchProgress()
  }, [])

  const fetchExercises = async () => {
    try {
      const res = await fetch(`/api/exercises?student_name=${studentName}`)
      const data = await res.json()
      setExercises(data)
      // Select first exercise
      for (const module in data) {
        if (data[module].length > 0) {
          setSelectedExercise(data[module][0].id)
          break
        }
      }
      setLoading(false)
    } catch (err) {
      console.error('Error fetching exercises:', err)
      setLoading(false)
    }
  }

  const fetchProgress = async () => {
    try {
      const res = await fetch(`/api/progress/${studentName}`)
      const data = await res.json()
      setProgress(data)
    } catch (err) {
      console.error('Error fetching progress:', err)
    }
  }

  const handleExerciseSelect = (exerciseId) => {
    setSelectedExercise(exerciseId)
  }

  const handleSubmitSuccess = () => {
    fetchProgress()
    fetchExercises()
  }

  if (loading) {
    return <div className="flex items-center justify-center h-screen text-slate-300">Loading...</div>
  }

  return (
    <div className="flex h-screen bg-slate-950">
      {/* Sidebar */}
      <div
        className={`${
          sidebarOpen ? 'w-64' : 'w-0'
        } bg-slate-900 border-r border-slate-700 overflow-hidden transition-all duration-300 flex flex-col`}
      >
        <div className="p-4 border-b border-slate-700 flex items-center gap-2">
          <BookOpen className="w-5 h-5 text-cyan-400" />
          <span className="font-semibold text-slate-50">SQL Tutor</span>
        </div>

        <div className="flex-1 overflow-y-auto">
          <ExerciseNavigator
            exercises={exercises}
            selectedExercise={selectedExercise}
            onSelect={handleExerciseSelect}
          />
        </div>

        <div className="p-4 border-t border-slate-700">
          <div className="text-xs text-slate-400 mb-3">Student: {studentName}</div>
          <button
            onClick={onLogout}
            className="w-full flex items-center gap-2 bg-red-900 hover:bg-red-800 text-red-100 px-3 py-2 rounded transition"
          >
            <LogOut className="w-4 h-4" />
            Logout
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar */}
        <div className="bg-slate-900 border-b border-slate-700 px-6 py-4 flex items-center justify-between">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 hover:bg-slate-800 rounded transition"
          >
            <Menu className="w-5 h-5 text-slate-400" />
          </button>

          {progress && (
            <div className="flex items-center gap-6">
              <ProgressBar progress={progress} />
            </div>
          )}
        </div>

        {/* Content Grid */}
        <div className="flex-1 overflow-hidden flex gap-4 p-4">
          {/* Left: Editor */}
          <div className="flex-1 flex flex-col overflow-hidden">
            <EditorPanel
              exerciseId={selectedExercise}
              studentName={studentName}
              onSubmitSuccess={handleSubmitSuccess}
            />
          </div>

          {/* Right: Schema Explorer */}
          <div className="w-80 overflow-hidden">
            <SchemaExplorer />
          </div>
        </div>
      </div>
    </div>
  )
}
