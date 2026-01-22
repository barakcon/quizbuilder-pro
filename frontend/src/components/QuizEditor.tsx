import { useEffect, useState } from 'react'
import { useQuizStore } from '../store/quizStore'
import { apiClient } from '../api/client'
import { QuestionCard } from './QuestionCard'
import { HistoryPanel } from './HistoryPanel'
import { ChatPanel } from './ChatPanel'
import { QuestionNav } from './QuestionNav'
import type { Question } from '../api/types'

interface QuizEditorProps {
  quizId: string
  onBack: () => void
}

export function QuizEditor({ quizId, onBack }: QuizEditorProps) {
  const { currentQuiz, loading, fetchQuiz, executeCommand, deleteQuiz } = useQuizStore()
  const [isAddingQuestion, setIsAddingQuestion] = useState(false)
  const [editingTitle, setEditingTitle] = useState(false)
  const [titleValue, setTitleValue] = useState('')
  const [showHistory, setShowHistory] = useState(false)
  const [activeQuestionId, setActiveQuestionId] = useState<string | null>(null)

  // Collapse state for desktop panels
  const [chatCollapsed, setChatCollapsed] = useState(false)
  const [navCollapsed, setNavCollapsed] = useState(false)

  // Mobile overlay state
  const [mobileChatOpen, setMobileChatOpen] = useState(false)
  const [mobileNavOpen, setMobileNavOpen] = useState(false)

  // Track desktop screen size
  const [isDesktop, setIsDesktop] = useState(window.innerWidth >= 1024)

  useEffect(() => {
    const handleResize = () => setIsDesktop(window.innerWidth >= 1024)
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  useEffect(() => {
    fetchQuiz(quizId)
  }, [quizId, fetchQuiz])

  useEffect(() => {
    if (currentQuiz) {
      setTitleValue(currentQuiz.title)
    }
  }, [currentQuiz])

  const handleAddQuestion = async (question: Omit<Question, 'id'> & { id?: string }) => {
    await executeCommand(quizId, 'add_question', {
      text: question.text,
      answers: question.answers,
      explanation: question.explanation,
    })
    setIsAddingQuestion(false)
  }

  const handleUpdateQuestion = async (question: Omit<Question, 'id'> & { id?: string }) => {
    await executeCommand(quizId, 'update_question', {
      question_id: question.id,
      text: question.text,
      answers: question.answers,
      explanation: question.explanation,
    })
  }

  const handleDeleteQuestion = async (questionId: string) => {
    if (confirm('Are you sure you want to delete this question?')) {
      await executeCommand(quizId, 'delete_question', {
        question_id: questionId,
      })
    }
  }

  const handleUpdateTitle = async () => {
    const trimmed = titleValue.trim()
    if (trimmed && trimmed !== currentQuiz?.title) {
      await executeCommand(quizId, 'update_title', { title: trimmed })
    }
    setEditingTitle(false)
  }

  const handleDeleteQuiz = async () => {
    if (confirm('Are you sure you want to delete this entire quiz? This cannot be undone.')) {
      await deleteQuiz(quizId)
      onBack()
    }
  }

  const handleExport = async () => {
    if (!currentQuiz) return

    try {
      const exportData = await apiClient.exportQuiz(quizId)
      const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${currentQuiz.title.replace(/\s+/g, '-').toLowerCase()}.json`
      a.click()
      URL.revokeObjectURL(url)
    } catch (err) {
      alert('Failed to export quiz')
    }
  }

  const handleQuestionClick = (questionId: string) => {
    setActiveQuestionId(questionId)
    const element = document.getElementById(`question-${questionId}`)
    element?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }

  // Calculate dynamic margin for main content
  const chatWidth = chatCollapsed ? 48 : 384
  const navWidth = navCollapsed ? 48 : 256
  const totalOffset = chatWidth + navWidth

  if (loading && !currentQuiz) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-gray-600">Loading quiz...</div>
      </div>
    )
  }

  if (!currentQuiz) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-gray-600">Quiz not found</div>
      </div>
    )
  }

  return (
    <>
      {/* Desktop: Always-visible Chat Panel with collapse */}
      <div className="hidden lg:block">
        <ChatPanel
          quizId={quizId}
          collapsed={chatCollapsed}
          onCollapse={() => setChatCollapsed(true)}
          onExpand={() => setChatCollapsed(false)}
        />
      </div>

      {/* Desktop: Always-visible Question Navigation with collapse */}
      <div className="hidden lg:block">
        <QuestionNav
          questions={currentQuiz.questions}
          activeQuestionId={activeQuestionId}
          onQuestionClick={handleQuestionClick}
          collapsed={navCollapsed}
          onCollapse={() => setNavCollapsed(true)}
          onExpand={() => setNavCollapsed(false)}
          chatCollapsed={chatCollapsed}
        />
      </div>

      {/* Mobile: Floating toggle buttons */}
      <div className="lg:hidden fixed bottom-4 right-4 flex flex-col gap-2 z-50">
        <button
          onClick={() => setMobileChatOpen(true)}
          className="w-12 h-12 rounded-full bg-indigo-600 text-white shadow-lg flex items-center justify-center text-xl hover:bg-indigo-700"
        >
          💬
        </button>
        <button
          onClick={() => setMobileNavOpen(true)}
          className="w-12 h-12 rounded-full bg-purple-600 text-white shadow-lg flex items-center justify-center text-xl hover:bg-purple-700"
        >
          📋
        </button>
      </div>

      {/* Mobile: Chat overlay */}
      {mobileChatOpen && (
        <div
          className="lg:hidden fixed inset-0 bg-black/50 z-50"
          onClick={() => setMobileChatOpen(false)}
        >
          <div onClick={(e) => e.stopPropagation()}>
            <ChatPanel
              quizId={quizId}
              isMobileOverlay
              onClose={() => setMobileChatOpen(false)}
            />
          </div>
        </div>
      )}

      {/* Mobile: Nav overlay */}
      {mobileNavOpen && (
        <div
          className="lg:hidden fixed inset-0 bg-black/50 z-50"
          onClick={() => setMobileNavOpen(false)}
        >
          <div onClick={(e) => e.stopPropagation()}>
            <QuestionNav
              questions={currentQuiz.questions}
              activeQuestionId={activeQuestionId}
              onQuestionClick={handleQuestionClick}
              isMobileOverlay
              onClose={() => setMobileNavOpen(false)}
            />
          </div>
        </div>
      )}

      {/* Main content with dynamic margin */}
      <div
        data-testid="main-content"
        className="px-8 py-10 transition-[margin-left] duration-300 ease-in-out"
        style={{
          marginLeft: isDesktop ? `${totalOffset}px` : '0px'
        }}
      >
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-sm text-slate-500 mb-6">
          <button onClick={onBack} className="hover:text-indigo-600 transition-colors">Home</button>
          <span>›</span>
          <button onClick={onBack} className="hover:text-indigo-600 transition-colors">My Quizzes</button>
          <span>›</span>
          <span className="text-indigo-600 font-medium">{currentQuiz.title}</span>
        </div>

        {/* Editor Header */}
        <div className="bg-white border border-slate-200 rounded-xl p-6 mb-8">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3 flex-1">
              {editingTitle ? (
                <input
                  type="text"
                  value={titleValue}
                  onChange={(e) => setTitleValue(e.target.value)}
                  onBlur={handleUpdateTitle}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') handleUpdateTitle()
                    if (e.key === 'Escape') {
                      setTitleValue(currentQuiz.title)
                      setEditingTitle(false)
                    }
                  }}
                  className="text-[28px] font-semibold text-slate-900 bg-indigo-50 px-3 py-1 rounded-lg border-2 border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  autoFocus
                />
              ) : (
                <>
                  <h1
                    className="text-[28px] font-semibold text-slate-900 cursor-pointer hover:text-indigo-600 transition-colors"
                    onClick={() => setEditingTitle(true)}
                  >
                    {currentQuiz.title}
                  </h1>
                  <span className="text-slate-400 text-xl cursor-pointer hover:text-indigo-600 transition-colors" onClick={() => setEditingTitle(true)}>✎</span>
                </>
              )}
            </div>
            <div className="flex items-center gap-2 text-[13px] text-green-600">
              <span className="w-2 h-2 bg-green-600 rounded-full animate-pulse"></span>
              Auto-saved
            </div>
          </div>
          <div className="text-sm text-slate-500 mb-4">
            {currentQuiz.questions.length} question{currentQuiz.questions.length !== 1 ? 's' : ''}
          </div>
          <div className="flex gap-3 flex-wrap">
            <button
              onClick={() => setShowHistory(true)}
              className="px-5 py-2.5 text-sm font-medium text-slate-600 bg-slate-50 border border-slate-200 rounded-lg hover:bg-slate-100 hover:border-slate-300 hover:-translate-y-0.5 transition-all inline-flex items-center gap-2"
            >
              ⏱️ History
            </button>
            <button
              onClick={handleExport}
              className="px-5 py-2.5 text-sm font-medium text-slate-600 bg-slate-50 border border-slate-200 rounded-lg hover:bg-slate-100 hover:border-slate-300 hover:-translate-y-0.5 transition-all inline-flex items-center gap-2"
            >
              ⤓ Export
            </button>
            <button
              onClick={handleDeleteQuiz}
              className="px-5 py-2.5 text-sm font-medium text-red-700 bg-red-50 border border-red-200 rounded-lg hover:bg-red-100 hover:border-red-300 hover:-translate-y-0.5 transition-all inline-flex items-center gap-2"
            >
              🗑️ Delete Quiz
            </button>
          </div>
        </div>

        {/* Questions */}
        <div className="space-y-6">
          {currentQuiz.questions.map((question, index) => (
            <div key={question.id} id={`question-${question.id}`}>
              <QuestionCard
                question={question}
                questionNumber={index + 1}
                onSave={handleUpdateQuestion}
                onDelete={() => handleDeleteQuestion(question.id)}
              />
            </div>
          ))}

          {isAddingQuestion ? (
            <QuestionCard
              onSave={handleAddQuestion}
              onCancel={() => setIsAddingQuestion(false)}
            />
          ) : (
            <button
              onClick={() => setIsAddingQuestion(true)}
              className="w-full py-4 px-5 text-sm font-medium text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 hover:-translate-y-0.5 hover:shadow-lg hover:shadow-indigo-500/40 transition-all inline-flex items-center justify-center gap-2"
            >
              <span>+</span> Add New Question
            </button>
          )}
        </div>
      </div>

      {/* History modal */}
      <HistoryPanel
        quizId={quizId}
        isOpen={showHistory}
        onClose={() => setShowHistory(false)}
      />
    </>
  )
}
