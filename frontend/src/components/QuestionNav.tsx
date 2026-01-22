import type { Question } from '../api/types'

interface QuestionNavProps {
  questions: Question[]
  activeQuestionId: string | null
  onQuestionClick: (questionId: string) => void
  collapsed?: boolean
  onCollapse?: () => void
  onExpand?: () => void
  chatCollapsed?: boolean
  isMobileOverlay?: boolean
  onClose?: () => void
}

export function QuestionNav({
  questions,
  activeQuestionId,
  onQuestionClick,
  collapsed = false,
  onCollapse,
  onExpand,
  chatCollapsed = false,
  isMobileOverlay = false,
  onClose
}: QuestionNavProps) {
  // Calculate left position based on chat state
  const leftPosition = chatCollapsed ? 'left-12' : 'left-96'

  // Collapsed view (icon bar)
  if (collapsed) {
    return (
      <div className={`fixed ${leftPosition} top-16 bottom-0 w-12 bg-gray-800 flex flex-col items-center gap-4 py-4 z-40 transition-all duration-300`}>
        <button
          onClick={onExpand}
          className="text-white text-2xl hover:scale-110 transition-transform"
          title="Questions"
        >
          📋
        </button>
        <div className="text-white text-xs">{questions.length}</div>
      </div>
    )
  }

  // Expanded view (full question list)
  const containerClasses = isMobileOverlay
    ? "fixed left-0 right-0 top-16 bottom-0 bg-gray-50 border-r border-gray-200 overflow-y-auto z-40"
    : `fixed ${leftPosition} top-16 bottom-0 w-64 bg-gray-50 border-r border-gray-200 overflow-y-auto z-40 transition-all duration-300`

  return (
    <div className={containerClasses}>
      <div className="p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold text-gray-900">
            Questions ({questions.length})
          </h3>
          <div className="flex gap-2">
            {onCollapse && !isMobileOverlay && (
              <button
                onClick={onCollapse}
                className="text-gray-500 hover:text-gray-700 text-xl"
                title="Collapse"
              >
                ‹
              </button>
            )}
            {isMobileOverlay && onClose && (
              <button
                onClick={onClose}
                className="text-gray-500 hover:text-gray-700 text-2xl"
              >
                ×
              </button>
            )}
          </div>
        </div>

        <div className="space-y-2">
          {questions.map((question, index) => {
            const questionPreview =
              question.text.length > 60
                ? question.text.substring(0, 60) + '...'
                : question.text

            return (
              <button
                key={question.id}
                onClick={() => {
                  onQuestionClick(question.id)
                  if (isMobileOverlay && onClose) {
                    onClose()
                  }
                }}
                className={`w-full text-left px-3 py-2 rounded-lg transition-colors ${
                  activeQuestionId === question.id
                    ? 'bg-indigo-100 border-2 border-indigo-500'
                    : 'bg-white border border-gray-200 hover:bg-gray-100'
                }`}
              >
                <div className="flex items-start justify-between">
                  <span className="text-xs font-medium text-gray-500">Q{index + 1}</span>
                </div>
                <p className="text-sm text-gray-700 mt-1 line-clamp-2">{questionPreview}</p>
              </button>
            )
          })}

          {questions.length === 0 && (
            <div className="text-center text-gray-500 py-4 text-sm">No questions yet</div>
          )}
        </div>
      </div>
    </div>
  )
}
