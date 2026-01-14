import { useEffect, useState } from 'react'

interface HealthStatus {
  status: string
  version: string
  timestamp: string
}

function App() {
  const [health, setHealth] = useState<HealthStatus | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    // Fetch health status from backend
    fetch('/api/health')
      .then((res) => res.json())
      .then((data) => setHealth(data))
      .catch((err) => setError(err.message))
  }, [])

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-16">
        <header className="text-center mb-12">
          <h1 className="text-5xl font-bold text-indigo-900 mb-4">
            QuizBuilder Pro
          </h1>
          <p className="text-xl text-gray-700">
            AI-Augmented Quiz Creation with Time Travel
          </p>
        </header>

        <main className="max-w-2xl mx-auto">
          <div className="bg-white rounded-lg shadow-xl p-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-6">
              Phase 0: Infrastructure Complete
            </h2>

            <div className="space-y-4">
              <div className="border-l-4 border-green-500 pl-4">
                <h3 className="font-semibold text-gray-700">Backend Status</h3>
                {health ? (
                  <div className="mt-2">
                    <p className="text-sm text-gray-600">
                      Status: <span className="font-mono text-green-600">{health.status}</span>
                    </p>
                    <p className="text-sm text-gray-600">
                      Version: <span className="font-mono">{health.version}</span>
                    </p>
                    <p className="text-sm text-gray-600">
                      Connected at: <span className="font-mono">{new Date(health.timestamp).toLocaleString()}</span>
                    </p>
                  </div>
                ) : error ? (
                  <p className="text-sm text-red-600 mt-2">
                    Error: {error}
                  </p>
                ) : (
                  <p className="text-sm text-gray-600 mt-2">
                    Connecting...
                  </p>
                )}
              </div>

              <div className="border-l-4 border-blue-500 pl-4">
                <h3 className="font-semibold text-gray-700">Frontend Status</h3>
                <p className="text-sm text-gray-600 mt-2">
                  React + TypeScript + Vite: <span className="font-mono text-green-600">Running</span>
                </p>
              </div>

              <div className="border-l-4 border-purple-500 pl-4">
                <h3 className="font-semibold text-gray-700">Next Steps</h3>
                <ul className="text-sm text-gray-600 mt-2 space-y-1">
                  <li>• Phase 1: Manual Quiz Creation</li>
                  <li>• Phase 2: Time Travel (Undo/Redo)</li>
                  <li>• Phase 3: AI Co-Pilot</li>
                  <li>• Phase 4: Advanced AI Features</li>
                </ul>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}

export default App
