import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { apiClient } from '../api/client'
import { useQuizStore } from '../store/quizStore'
import { useUsageStore } from '../store/usageStore'

const QUICK_PROMPTS = [
  "Create a quiz about Ancient Rome's greatest achievements",
  'Make a beginner-friendly quiz about how the human brain works',
  'Generate a Python quiz covering loops, functions, and data structures',
  'Create a quiz on SpaceX and modern space exploration',
  'Make a fun trivia quiz about 90s movies and TV shows',
  'Generate a quiz on Marvel Cinematic Universe phases 1-3',
  'Create a React hooks quiz for intermediate developers',
  'Generate a quiz on the Renaissance art movement',
  'Create a quiz about effective time management techniques',
  'Generate a quiz on digital marketing fundamentals',
]

export function GenerationBox() {
  const [prompt, setPrompt] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const navigate = useNavigate()
  const addQuiz = useQuizStore((state) => state.addQuiz)
  const { incrementPrompts, addTokens, addCost } = useUsageStore()

  const handleGenerate = async (promptText: string) => {
    if (!promptText.trim() || isGenerating) return

    setIsGenerating(true)
    try {
      const response = await apiClient.generateQuiz({ prompt: promptText })

      addQuiz(response.quiz)
      incrementPrompts()
      addTokens(response.tokens_used)
      addCost(response.cost_usd)

      navigate(`/quiz/${response.quiz.id}`)
    } catch (error) {
      console.error('Failed to generate quiz:', error)
      alert('Failed to generate quiz. Please try again.')
    } finally {
      setIsGenerating(false)
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    handleGenerate(prompt)
  }

  const handleQuickPrompt = (quickPrompt: string) => {
    setPrompt(quickPrompt)
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-8">
      <h2 className="text-2xl font-bold mb-4 bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
        Generate a Quiz with AI
      </h2>

      <form onSubmit={handleSubmit} className="mb-6">
        <div className="flex gap-3">
          <input
            type="text"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="What quiz do you want to create?"
            className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            disabled={isGenerating}
          />
          <button
            type="submit"
            disabled={isGenerating || !prompt.trim()}
            className="px-6 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-medium rounded-lg hover:from-indigo-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {isGenerating ? 'Generating...' : 'Generate'}
          </button>
        </div>
      </form>

      <div>
        <h3 className="text-sm font-medium text-gray-700 mb-3">Quick Prompts:</h3>
        <div className="flex flex-wrap gap-2">
          {QUICK_PROMPTS.map((quickPrompt, index) => (
            <button
              key={index}
              onClick={() => handleQuickPrompt(quickPrompt)}
              disabled={isGenerating}
              className="px-3 py-1.5 text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-full transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {quickPrompt}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
