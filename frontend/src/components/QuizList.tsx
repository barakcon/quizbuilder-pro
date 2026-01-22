import { useEffect, useState } from 'react'
import { useQuizStore } from '../store/quizStore'
import { GenerationBox } from './GenerationBox'
import { UsageStats } from './UsageStats'
import { getRelativeTime } from '../utils/time'

interface QuizListProps {
  onSelectQuiz: (quizId: string) => void
}

export function QuizList({ onSelectQuiz }: QuizListProps) {
  const { quizzes, loading, fetchQuizzes, deleteQuiz } = useQuizStore()
  const [deletingId, setDeletingId] = useState<string | null>(null)

  useEffect(() => {
    fetchQuizzes()
  }, [fetchQuizzes])

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    if (confirm('Are you sure you want to delete this quiz?')) {
      setDeletingId(id)
      await deleteQuiz(id)
      setDeletingId(null)
    }
  }

  if (loading && quizzes.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-slate-600">Loading quizzes...</div>
      </div>
    )
  }

  return (
    <div className="max-w-[1400px] mx-auto px-8 py-10">
      <GenerationBox />

      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-[32px] font-bold text-slate-900 mb-2">My Quizzes</h1>
          <p className="text-base text-slate-500">
            {quizzes.length} {quizzes.length === 1 ? 'quiz' : 'quizzes'} · {quizzes.reduce((sum, q) => sum + q.question_count, 0)} total questions
          </p>
        </div>
        <UsageStats />
      </div>

      {quizzes.length === 0 ? (
        <div className="text-center py-20 px-10 bg-white rounded-2xl border-2 border-dashed border-slate-300 mt-8">
          <div className="text-6xl mb-6 animate-bounce">📝</div>
          <h3 className="text-2xl font-semibold text-slate-900 mb-3">No quizzes yet</h3>
          <p className="text-base text-slate-500 mb-8">
            Get started by creating your first quiz using the button above!
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {quizzes.map((quiz) => (
            <div
              key={quiz.id}
              onClick={() => onSelectQuiz(quiz.id)}
              className="group relative bg-white border border-slate-200 rounded-xl p-6 cursor-pointer transition-all duration-200 hover:-translate-y-1 hover:shadow-xl hover:border-indigo-200"
            >
              {/* Top gradient bar */}
              <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-t-xl opacity-0 group-hover:opacity-100 transition-opacity"></div>

              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-slate-900 mb-2">{quiz.title}</h3>
                </div>
                <div className="text-xl opacity-50">📝</div>
              </div>

              <div className="space-y-1.5 mb-4">
                <div className="flex items-center gap-2 text-[13px] text-slate-500">
                  <span className="text-base">📝</span>
                  <span>{quiz.question_count} questions</span>
                </div>
                <div className="flex items-center gap-2 text-[13px] text-slate-500">
                  <span className="text-base">📅</span>
                  <span>{getRelativeTime(quiz.created_at)}</span>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2 mt-4 pt-4 border-t border-slate-100">
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    onSelectQuiz(quiz.id)
                  }}
                  className="px-3 py-2 text-xs font-medium bg-slate-50 text-slate-600 rounded-md hover:bg-slate-100 hover:text-slate-900 hover:-translate-y-0.5 transition-all"
                >
                  📝 Edit
                </button>
                <button
                  onClick={(e) => handleDelete(quiz.id, e)}
                  disabled={deletingId === quiz.id}
                  className="px-3 py-2 text-xs font-medium bg-slate-50 text-slate-600 rounded-md hover:bg-red-50 hover:text-red-600 hover:-translate-y-0.5 transition-all disabled:opacity-50"
                >
                  {deletingId === quiz.id ? '...' : '🗑️ Delete'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
