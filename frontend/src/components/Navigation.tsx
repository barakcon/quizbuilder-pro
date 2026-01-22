import { useLocation } from 'react-router-dom'

interface NavigationProps {
  onNavigate: () => void
  onImport?: () => void
  onNewQuiz?: () => void
  onLogoClick?: () => void
}

export function Navigation({ onNavigate, onImport, onNewQuiz, onLogoClick }: NavigationProps) {
  const location = useLocation()
  const isHome = location.pathname === '/'

  return (
    <nav className="fixed top-0 left-0 right-0 bg-white border-b border-slate-200 h-16 z-50 shadow-sm">
      <div className="max-w-[1400px] mx-auto px-8 h-full flex items-center justify-between">
        {/* Left: Logo and Brand + Navigation */}
        <div className="flex items-center gap-12">
          {/* Logo & Brand */}
          <div
            onClick={onLogoClick}
            className="flex items-center gap-3 cursor-pointer hover:scale-[1.02] transition-transform"
          >
            <div className="w-10 h-10 rounded-[10px] bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shadow-md shadow-indigo-500/30">
              <span className="text-white font-bold text-lg">QB</span>
            </div>
            <div className="flex flex-col">
              <div className="text-lg font-bold text-slate-900 leading-tight tracking-tight">QuizBuilder Pro</div>
              <div className="text-[11px] text-slate-500 tracking-wide">AI-Powered Quiz Platform</div>
            </div>
          </div>

          {/* Main Navigation */}
          <div className="flex items-center gap-1">
            <button
              onClick={onNavigate}
              className={`relative px-5 py-2.5 text-[15px] font-medium rounded-lg transition-all ${
                isHome
                  ? 'text-indigo-600 bg-indigo-50'
                  : 'text-slate-500 hover:text-indigo-600 hover:bg-slate-50'
              }`}
            >
              My Quizzes
              {isHome && (
                <span className="absolute bottom-0 left-5 right-5 h-[3px] bg-indigo-600 rounded-t-full"></span>
              )}
            </button>
          </div>
        </div>

        {/* Right: Action Buttons and User Avatar */}
        <div className="flex items-center gap-3">
          {onImport && (
            <button
              onClick={onImport}
              className="px-5 py-2.5 text-sm font-medium text-slate-600 bg-slate-50 border border-slate-200 rounded-lg hover:bg-slate-100 hover:border-slate-300 hover:-translate-y-0.5 transition-all inline-flex items-center gap-2"
            >
              <span>↑</span> Import Quiz
            </button>
          )}
          {onNewQuiz && (
            <button
              onClick={onNewQuiz}
              className="px-5 py-2.5 text-sm font-medium text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 hover:-translate-y-0.5 hover:shadow-lg hover:shadow-indigo-500/40 transition-all inline-flex items-center gap-2"
            >
              <span>+</span> New Quiz
            </button>
          )}

          {/* User Avatar */}
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-amber-500 to-red-500 flex items-center justify-center text-white font-semibold text-sm cursor-pointer border-2 border-white shadow-md hover:scale-110 transition-transform">
            U
          </div>
        </div>
      </div>
    </nav>
  )
}
