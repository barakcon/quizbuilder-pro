import { render, screen, fireEvent } from '@testing-library/react'
import { vi } from 'vitest'
import { ChatPanel } from '../ChatPanel'

// Mock the stores
vi.mock('../../store/quizStore', () => ({
  useQuizStore: () => ({
    updateQuiz: vi.fn()
  })
}))

vi.mock('../../store/usageStore', () => ({
  useUsageStore: () => ({
    incrementPrompts: vi.fn(),
    addTokens: vi.fn(),
    addCost: vi.fn()
  })
}))

// Mock the API client
vi.mock('../../api/client', () => ({
  apiClient: {
    getChatHistory: vi.fn().mockResolvedValue({ messages: [] }),
    chatWithQuiz: vi.fn().mockResolvedValue({
      message: 'Test response',
      status: 'success',
      errors: [],
      tokens_used: 100,
      cost_usd: 0.01
    })
  }
}))

describe('ChatPanel Component', () => {

  const defaultProps = {
    quizId: 'test-quiz-123'
  }

  test('renders expanded by default', () => {
    render(<ChatPanel {...defaultProps} />)

    expect(screen.getByText(/Chat with Sancho/i)).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/Ask Sancho/i)).toBeInTheDocument()
  })

  test('renders collapsed icon bar when collapsed prop is true', () => {
    render(<ChatPanel {...defaultProps} collapsed={true} />)

    expect(screen.queryByText(/Chat with Sancho/i)).not.toBeInTheDocument()
    expect(screen.getByTitle(/Open Chat/i)).toBeInTheDocument()
  })

  test('calls onCollapse when collapse button clicked', () => {
    const onCollapse = vi.fn()
    render(<ChatPanel {...defaultProps} onCollapse={onCollapse} />)

    const collapseBtn = screen.getByTitle(/Collapse/i)
    fireEvent.click(collapseBtn)

    expect(onCollapse).toHaveBeenCalledTimes(1)
  })

  test('calls onExpand when expand button clicked in collapsed state', () => {
    const onExpand = vi.fn()
    render(<ChatPanel {...defaultProps} collapsed={true} onExpand={onExpand} />)

    const expandBtn = screen.getByTitle(/Open Chat/i)
    fireEvent.click(expandBtn)

    expect(onExpand).toHaveBeenCalledTimes(1)
  })

  test('shows close button in mobile overlay mode', () => {
    const onClose = vi.fn()
    render(<ChatPanel {...defaultProps} isMobileOverlay={true} onClose={onClose} />)

    const closeBtn = screen.getByRole('button', { name: '' })
    expect(closeBtn).toBeInTheDocument()
  })

  test('does not show collapse button in mobile overlay mode', () => {
    const onClose = vi.fn()
    render(<ChatPanel {...defaultProps} isMobileOverlay={true} onClose={onClose} />)

    expect(screen.queryByTitle(/Collapse/i)).not.toBeInTheDocument()
  })
})
