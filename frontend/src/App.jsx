import React, { useState, useEffect } from 'react'
import './index.css'
import Dashboard from './components/Dashboard'

function App() {
  const [studentName, setStudentName] = useState('')
  const [isLoggedIn, setIsLoggedIn] = useState(false)

  const handleLogin = (name) => {
    setStudentName(name)
    setIsLoggedIn(true)
  }

  const handleLogout = () => {
    setStudentName('')
    setIsLoggedIn(false)
  }

  return (
    <div className="min-h-screen bg-slate-950">
      {!isLoggedIn ? (
        <LoginScreen onLogin={handleLogin} />
      ) : (
        <Dashboard studentName={studentName} onLogout={handleLogout} />
      )}
    </div>
  )
}

function LoginScreen({ onLogin }) {
  const [name, setName] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (name.trim()) {
      onLogin(name)
    }
  }

  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="w-full max-w-md p-8 bg-slate-900 rounded-lg border border-slate-700 shadow-2xl">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-cyan-400 mb-2">SQL Tutor</h1>
          <p className="text-slate-300">Durham Business School · MSc Quantitative Finance</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Student Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Enter your name"
              className="w-full px-4 py-3 bg-slate-800 border border-slate-600 rounded-lg text-slate-50 placeholder-slate-400 focus:outline-none focus:border-cyan-500"
              autoFocus
            />
          </div>

          <button
            type="submit"
            disabled={!name.trim()}
            className="w-full bg-cyan-600 hover:bg-cyan-700 disabled:opacity-50 disabled:cursor-not-allowed text-white font-semibold py-3 rounded-lg transition"
          >
            Start Learning
          </button>
        </form>

        <div className="mt-8 p-4 bg-slate-800 rounded-lg border border-slate-700 text-sm text-slate-300">
          <p className="font-semibold text-slate-200 mb-2">🎓 What's Inside:</p>
          <ul className="space-y-1 list-disc list-inside">
            <li>18 SQL exercises across 4 modules</li>
            <li>Real financial datasets</li>
            <li>Progressive difficulty levels</li>
            <li>Auto-grading & feedback</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default App
