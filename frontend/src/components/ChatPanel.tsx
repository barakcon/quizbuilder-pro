import { useEffect, useRef, useState } from 'react'
import { apiClient } from '../api/client'
import type { ChatMessage } from '../api/types'
import { useQuizStore } from '../store/quizStore'
import { useUsageStore } from '../store/usageStore'

interface ChatPanelProps {
  quizId: string
  collapsed?: boolean
  onCollapse?: () => void
  onExpand?: () => void
  isMobileOverlay?: boolean
  onClose?: () => void
}

export function ChatPanel({
  quizId,
  collapsed = false,
  onCollapse,
  onExpand,
  isMobileOverlay = false,
  onClose
}: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [isLoadingHistory, setIsLoadingHistory] = useState(false)
  const [localTokens, setLocalTokens] = useState(0)
  const [localCost, setLocalCost] = useState(0)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const updateQuiz = useQuizStore((state) => state.updateQuiz)
  const { incrementPrompts, addTokens, addCost } = useUsageStore()

  useEffect(() => {
    // Reset counters when quiz changes
    setLocalTokens(0)
    setLocalCost(0)

    if (!collapsed) {
      loadChatHistory()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [collapsed, quizId])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const loadChatHistory = async () => {
    setIsLoadingHistory(true)
    try {
      const response = await apiClient.getChatHistory(quizId)
      setMessages(response.messages)
    } catch (error) {
      console.error('Failed to load chat history:', error)
    } finally {
      setIsLoadingHistory(false)
    }
  }

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isSending) return

    const userMessage = input.trim()
    setInput('')
    setIsSending(true)

    setMessages((prev) => [
      ...prev,
      {
        id: crypto.randomUUID(),
        quiz_id: quizId,
        role: 'user',
        content: userMessage,
        timestamp: new Date().toISOString(),
      },
    ])

    try {
      const response = await apiClient.chatWithQuiz(quizId, { message: userMessage })

      if (response.quiz) {
        updateQuiz(response.quiz)
      }

      // Build message content that includes errors for user
      let messageContent = response.message

      if (response.status === 'partial' && response.errors.length > 0) {
        messageContent += '\n\n⚠️ Some commands failed:\n' +
          response.errors.map(e => `❌ ${e}`).join('\n')
      }

      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          quiz_id: quizId,
          role: 'assistant',
          content: messageContent,
          timestamp: new Date().toISOString(),
          tokens_used: response.tokens_used,
          isError: response.status === 'error',
        },
      ])

      incrementPrompts()
      addTokens(response.tokens_used)
      addCost(response.cost_usd)
      setLocalTokens((prev) => prev + response.tokens_used)
      setLocalCost((prev) => prev + response.cost_usd)

      if (response.status === 'success') {
        console.log('✅', response.message)
      } else if (response.status === 'partial') {
        console.warn('⚠️', response.message, '(Some commands failed)', response.errors)
      } else {
        console.error('❌ Failed:', response.errors.join(', '))
      }
    } catch (error) {
      console.error('Failed to send message:', error)
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          quiz_id: quizId,
          role: 'assistant',
          content: 'Sorry, I encountered an error. Please try again.',
          timestamp: new Date().toISOString(),
          isError: true,
        },
      ])
    } finally {
      setIsSending(false)
    }
  }

  // Collapsed view (icon bar)
  if (collapsed) {
    return (
      <div className="fixed left-0 top-16 bottom-0 w-12 bg-gray-800 flex flex-col items-center gap-4 py-4 z-50 transition-all duration-300">
        <button
          onClick={onExpand}
          className="text-white text-2xl hover:scale-110 transition-transform"
          title="Open Chat"
        >
          💬
        </button>
      </div>
    )
  }

  // Expanded view (full chat UI)
  const containerClasses = isMobileOverlay
    ? "fixed left-0 right-0 top-16 bottom-0 bg-white shadow-xl border-r border-gray-200 flex flex-col z-50"
    : "fixed left-0 top-16 bottom-0 w-96 bg-white shadow-xl border-r border-gray-200 flex flex-col z-50 transition-all duration-300"

  return (
    <div className={containerClasses}>
      <div className="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
        <h3 className="font-semibold text-gray-900">Chat with Sancho</h3>
        <div className="flex gap-2">
          {onCollapse && !isMobileOverlay && (
            <button
              onClick={onCollapse}
              className="text-gray-500 hover:text-gray-700 transition-colors text-xl"
              title="Collapse"
            >
              ‹
            </button>
          )}
          {isMobileOverlay && onClose && (
            <button
              onClick={onClose}
              className="text-gray-500 hover:text-gray-700 transition-colors"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {isLoadingHistory ? (
          <div className="text-center text-gray-500 py-8">
            <div className="flex justify-center items-center gap-2">
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100" />
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200" />
            </div>
            <p className="mt-3">Loading chat history...</p>
          </div>
        ) : messages.length === 0 ? (
          <div className="text-center text-gray-500 py-8">
            <p>Ask Sancho to modify your quiz!</p>
            <p className="text-sm mt-2">Try: "Add 3 questions about Python loops"</p>
          </div>
        ) : null}

        {!isLoadingHistory && messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-lg px-4 py-2 ${
                message.role === 'user'
                  ? 'bg-indigo-600 text-white'
                  : message.isError
                  ? 'bg-red-100 text-red-800 border border-red-300'
                  : 'bg-gray-100 text-gray-900'
              }`}
            >
              {message.isError && <span className="mr-2">⚠️</span>}
              <p className="text-sm whitespace-pre-wrap inline">{message.content}</p>
            </div>
          </div>
        ))}

        {isSending && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-lg px-4 py-2">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100" />
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200" />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-gray-200 p-4">
        <div className="text-xs text-gray-500 mb-2">
          {messages.length > 0 ? Math.floor(messages.length / 2) : 0} prompts • {localTokens} tokens
          • ${localCost.toFixed(4)}
        </div>

        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask Sancho to modify your quiz..."
            className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent text-sm"
            disabled={isSending}
          />
          <button
            type="submit"
            disabled={isSending || !input.trim()}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm font-medium"
          >
            Send
          </button>
        </form>
      </div>
    </div>
  )
}
