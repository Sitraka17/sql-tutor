import React, { useState, useEffect } from 'react'
import { ChevronDown, Database } from 'lucide-react'

export default function SchemaExplorer() {
  const [schema, setSchema] = useState({})
  const [expandedTables, setExpandedTables] = useState({})
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchSchema()
  }, [])

  const fetchSchema = async () => {
    try {
      const res = await fetch('/api/schema')
      const data = await res.json()
      setSchema(data)
      
      // Expand all tables by default
      const expanded = {}
      for (const table in data) {
        expanded[table] = true
      }
      setExpandedTables(expanded)
      setLoading(false)
    } catch (err) {
      console.error('Error fetching schema:', err)
      setLoading(false)
    }
  }

  const toggleTable = (table) => {
    setExpandedTables(prev => ({
      ...prev,
      [table]: !prev[table]
    }))
  }

  if (loading) {
    return <div className="text-slate-300 text-sm p-4">Loading schema...</div>
  }

  return (
    <div className="h-full flex flex-col bg-slate-900 rounded-lg border border-slate-700 overflow-hidden">
      <div className="bg-slate-800 border-b border-slate-700 px-4 py-3 flex items-center gap-2">
        <Database className="w-4 h-4 text-cyan-400" />
        <span className="font-semibold text-slate-50 text-sm">Database Schema</span>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {Object.entries(schema).map(([tableName, tableInfo]) => (
          <div key={tableName}>
            <button
              onClick={() => toggleTable(tableName)}
              className="w-full flex items-center gap-2 text-sm font-semibold text-cyan-400 hover:text-cyan-300 transition p-2 rounded hover:bg-slate-800"
            >
              <ChevronDown
                className={`w-3 h-3 transition ${expandedTables[tableName] ? '' : '-rotate-90'}`}
              />
              <span className="truncate text-left flex-1">{tableName}</span>
              <span className="text-xs text-slate-400">{tableInfo.row_count.toLocaleString()}</span>
            </button>

            {expandedTables[tableName] && (
              <div className="ml-4 mt-1 space-y-1 bg-slate-800 rounded p-2 border border-slate-700">
                {tableInfo.columns.map(col => (
                  <div key={col.name} className="text-xs text-slate-400">
                    <div className="font-mono text-slate-300">{col.name}</div>
                    <div className="text-slate-500 text-xs ml-1">{col.type}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
