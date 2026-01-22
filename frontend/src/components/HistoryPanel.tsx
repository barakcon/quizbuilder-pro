import { useEffect } from 'react'
import { useQuizStore } from '../store/quizStore'
import type { AuditLogEntry } from '../api/types'

interface HistoryPanelProps {
  quizId: string
  isOpen: boolean
  onClose: () => void
}

export function HistoryPanel({ quizId, isOpen, onClose }: HistoryPanelProps) {
  const { history, historyLoading, fetchHistory, rollbackToEvent } = useQuizStore()

  useEffect(() => {
    if (isOpen) {
      fetchHistory(quizId)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen, quizId])

  const handleRollback = async (eventId: string, action: string) => {
    if (confirm(`Rollback to this point? This will restore the quiz to the state after "${action}".`)) {
      try {
        await rollbackToEvent(quizId, eventId)
        onClose()
      } catch (error) {
        // Error is handled by store
        console.error('Rollback failed:', error)
      }
    }
  }

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-3xl max-h-[80vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-2xl font-bold">Quiz History</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl font-bold"
          >
            ×
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {historyLoading ? (
            <div className="text-center py-8 text-gray-500">Loading history...</div>
          ) : history && history.total_events > 0 ? (
            <div className="space-y-4">
              <p className="text-sm text-gray-600 mb-4">
                Total events: {history.total_events}
              </p>
              <div className="relative">
                {/* Timeline line */}
                <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-200" />

                {/* Events */}
                {history.events.map((entry, index) => (
                  <HistoryEventCard
                    key={entry.event_id}
                    entry={entry}
                    isFirst={index === 0}
                    onRollback={handleRollback}
                  />
                ))}
              </div>
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              No history yet. Make some changes to see them here.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

interface HistoryEventCardProps {
  entry: AuditLogEntry
  isFirst: boolean
  onRollback: (eventId: string, action: string) => void
}

function HistoryEventCard({ entry, isFirst, onRollback }: HistoryEventCardProps) {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleString()
  }

  const getActionDisplay = (action: string) => {
    const actionMap: Record<string, string> = {
      update_title: 'Updated Title',
      add_question: 'Added Question',
      update_question: 'Updated Question',
      delete_question: 'Deleted Question',
      rollback: 'Rolled Back',
    }
    return actionMap[action] || action
  }

  const getActionColor = (action: string) => {
    const colorMap: Record<string, string> = {
      update_title: 'bg-blue-100 text-blue-800',
      add_question: 'bg-green-100 text-green-800',
      update_question: 'bg-yellow-100 text-yellow-800',
      delete_question: 'bg-red-100 text-red-800',
      rollback: 'bg-gray-100 text-gray-800',
    }
    return colorMap[action] || 'bg-gray-100 text-gray-800'
  }

  const renderChangeSummary = (entry: AuditLogEntry) => {
    const { action, snapshot_before, snapshot_after } = entry

    if (action === 'update_title') {
      return (
        <div className="text-sm text-gray-600 mt-2">
          <span className="line-through">{snapshot_before.title}</span>
          {' → '}
          <span className="font-medium">{snapshot_after.title}</span>
        </div>
      )
    }

    if (action === 'add_question') {
      const addedCount = snapshot_after.questions.length - snapshot_before.questions.length
      return (
        <div className="text-sm text-gray-600 mt-2">
          Added {addedCount} question(s) (Total: {snapshot_after.questions.length})
        </div>
      )
    }

    if (action === 'delete_question') {
      const deletedCount = snapshot_before.questions.length - snapshot_after.questions.length
      return (
        <div className="text-sm text-gray-600 mt-2">
          Deleted {deletedCount} question(s) (Total: {snapshot_after.questions.length})
        </div>
      )
    }

    if (action === 'update_question') {
      return (
        <div className="text-sm text-gray-600 mt-2">
          Modified question content
        </div>
      )
    }

    if (action === 'rollback') {
      return (
        <div className="text-sm text-gray-600 mt-2">
          Restored to previous state
        </div>
      )
    }

    return null
  }

  return (
    <div className="relative pl-12 pb-8">
      {/* Timeline dot */}
      <div
        className={`absolute left-2.5 w-3 h-3 rounded-full border-2 border-white ${
          isFirst ? 'bg-blue-500' : 'bg-gray-400'
        }`}
      />

      {/* Event card */}
      <div className="bg-gray-50 rounded-lg p-4 border border-gray-200 hover:border-gray-300 transition-colors">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-1">
              <span className={`text-xs font-medium px-2 py-1 rounded ${getActionColor(entry.action)}`}>
                {getActionDisplay(entry.action)}
              </span>
              {isFirst && (
                <span className="text-xs font-medium px-2 py-1 rounded bg-blue-500 text-white">
                  Current
                </span>
              )}
            </div>
            <div className="text-xs text-gray-500 mb-2">{formatDate(entry.timestamp)}</div>
            {entry.message && (
              <div className="text-sm text-gray-700 mb-2">{entry.message}</div>
            )}
            {renderChangeSummary(entry)}
          </div>

          {/* Rollback button (not shown for current state) */}
          {!isFirst && (
            <button
              onClick={() => onRollback(entry.event_id, getActionDisplay(entry.action))}
              className="ml-4 px-3 py-1 text-sm bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors whitespace-nowrap"
            >
              Rollback
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
