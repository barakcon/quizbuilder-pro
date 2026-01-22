import { useState } from 'react'
import { BrowserRouter, Routes, Route, useNavigate, useParams } from 'react-router-dom'
import { Navigation } from './components/Navigation'
import { QuizList } from './components/QuizList'
import { QuizEditor } from './components/QuizEditor'
import { CreateQuizModal } from './components/CreateQuizModal'
import { useQuizStore } from './store/quizStore'

function QuizEditorRoute() {
  const { quizId } = useParams<{ quizId: string }>()
  const navigate = useNavigate()

  if (!quizId) {
    navigate('/')
    return null
  }

  return <QuizEditor quizId={quizId} onBack={() => navigate('/')} />
}

function AppContent() {
  const [showCreateModal, setShowCreateModal] = useState(false)
  const navigate = useNavigate()
  const { importQuiz } = useQuizStore()

  const handleSelectQuiz = (quizId: string) => {
    navigate(`/quiz/${quizId}`)
  }

  const handleNavigate = () => {
    navigate('/')
  }

  const handleImport = () => {
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = '.json'
    input.onchange = async (e) => {
      const file = (e.target as HTMLInputElement).files?.[0]
      if (!file) return

      try {
        const text = await file.text()
        const data = JSON.parse(text)
        const quiz = await importQuiz(data)
        navigate(`/quiz/${quiz.id}`)
      } catch (err) {
        alert(err instanceof Error ? err.message : 'Invalid quiz file')
      }
    }
    input.click()
  }

  const handleNewQuiz = () => {
    setShowCreateModal(true)
  }

  const handleQuizCreated = (quizId: string) => {
    setShowCreateModal(false)
    navigate(`/quiz/${quizId}`)
  }

  const handleLogoClick = () => {
    navigate('/')
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Navigation
        onNavigate={handleNavigate}
        onImport={handleImport}
        onNewQuiz={handleNewQuiz}
        onLogoClick={handleLogoClick}
      />

      {/* Add padding-top to account for fixed navigation (h-16 = 64px) */}
      <main className="pt-16">
        <Routes>
          <Route path="/" element={<QuizList onSelectQuiz={handleSelectQuiz} />} />
          <Route path="/quiz/:quizId" element={<QuizEditorRoute />} />
        </Routes>
      </main>

      <CreateQuizModal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        onSuccess={handleQuizCreated}
      />
    </div>
  )
}

function App() {
  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
  )
}

export default App
