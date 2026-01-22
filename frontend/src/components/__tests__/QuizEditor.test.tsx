import { render, screen, fireEvent } from '@testing-library/react'
import { vi } from 'vitest'
import { QuizEditor } from '../QuizEditor'
import { BrowserRouter } from 'react-router-dom'

// Mock dependencies
vi.mock('../ChatPanel', () => ({
  ChatPanel: ({ collapsed, onCollapse, onExpand }: any) => (
    <div data-testid="chat-panel" data-collapsed={collapsed}>
      {!collapsed && <button onClick={onCollapse}>Collapse Chat</button>}
      {collapsed && <button onClick={onExpand}>Expand Chat</button>}
    </div>
  )
}))

vi.mock('../QuestionNav', () => ({
  QuestionNav: ({ collapsed, onCollapse, onExpand, chatCollapsed }: any) => (
    <div data-testid="question-nav" data-collapsed={collapsed} data-chat-collapsed={chatCollapsed}>
      {!collapsed && <button onClick={onCollapse}>Collapse Nav</button>}
      {collapsed && <button onClick={onExpand}>Expand Nav</button>}
    </div>
  )
}))

// QuickMenu is no longer used - buttons are inline

vi.mock('../HistoryPanel', () => ({
  HistoryPanel: () => <div data-testid="history-panel" />
}))

vi.mock('../QuestionCard', () => ({
  QuestionCard: () => <div data-testid="question-card" />
}))

// Mock stores
const mockFetchQuiz = vi.fn()
const mockExecuteCommand = vi.fn()
const mockDeleteQuiz = vi.fn()

vi.mock('../../store/quizStore', () => ({
  useQuizStore: () => ({
    currentQuiz: {
      id: 'test-quiz',
      title: 'Test Quiz',
      questions: [
        { id: 'q1', text: 'Question 1', answers: [], explanation: '' },
        { id: 'q2', text: 'Question 2', answers: [], explanation: '' }
      ]
    },
    loading: false,
    fetchQuiz: mockFetchQuiz,
    executeCommand: mockExecuteCommand,
    deleteQuiz: mockDeleteQuiz
  })
}))

vi.mock('../../api/client', () => ({
  apiClient: {
    exportQuiz: vi.fn().mockResolvedValue({ quiz: 'data' })
  }
}))

describe('QuizEditor - Three Column Layout', () => {

  const defaultProps = {
    quizId: 'test-quiz-123',
    onBack: vi.fn()
  }

  beforeEach(() => {
    vi.clearAllMocks()
    // Mock window.innerWidth for desktop
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 1280
    })
  })

  test('renders with both panels expanded by default', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    const chatPanel = screen.getByTestId('chat-panel')
    const questionNav = screen.getByTestId('question-nav')

    expect(chatPanel).toHaveAttribute('data-collapsed', 'false')
    expect(questionNav).toHaveAttribute('data-collapsed', 'false')
  })

  test('chat panel collapses when collapse button clicked', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    const collapseBtn = screen.getByText('Collapse Chat')
    fireEvent.click(collapseBtn)

    const chatPanel = screen.getByTestId('chat-panel')
    expect(chatPanel).toHaveAttribute('data-collapsed', 'true')
  })

  test('chat panel expands when expand button clicked', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    // Collapse first
    fireEvent.click(screen.getByText('Collapse Chat'))

    // Then expand
    const expandBtn = screen.getByText('Expand Chat')
    fireEvent.click(expandBtn)

    const chatPanel = screen.getByTestId('chat-panel')
    expect(chatPanel).toHaveAttribute('data-collapsed', 'false')
  })

  test('question nav collapses when collapse button clicked', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    const collapseBtn = screen.getByText('Collapse Nav')
    fireEvent.click(collapseBtn)

    const questionNav = screen.getByTestId('question-nav')
    expect(questionNav).toHaveAttribute('data-collapsed', 'true')
  })

  test('question nav expands when expand button clicked', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    // Collapse first
    fireEvent.click(screen.getByText('Collapse Nav'))

    // Then expand
    const expandBtn = screen.getByText('Expand Nav')
    fireEvent.click(expandBtn)

    const questionNav = screen.getByTestId('question-nav')
    expect(questionNav).toHaveAttribute('data-collapsed', 'false')
  })

  test('main content has correct margin when both panels expanded', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    const mainContent = screen.getByTestId('main-content')
    // 384px (chat) + 256px (nav) = 640px
    expect(mainContent).toHaveStyle({ marginLeft: '640px' })
  })

  test('main content margin adjusts when chat collapses', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Chat'))

    const mainContent = screen.getByTestId('main-content')
    // 48px (chat collapsed) + 256px (nav) = 304px
    expect(mainContent).toHaveStyle({ marginLeft: '304px' })
  })

  test('main content margin adjusts when nav collapses', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Nav'))

    const mainContent = screen.getByTestId('main-content')
    // 384px (chat) + 48px (nav collapsed) = 432px
    expect(mainContent).toHaveStyle({ marginLeft: '432px' })
  })

  test('main content margin adjusts when both panels collapse', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Chat'))
    fireEvent.click(screen.getByText('Collapse Nav'))

    const mainContent = screen.getByTestId('main-content')
    // 48px (chat collapsed) + 48px (nav collapsed) = 96px
    expect(mainContent).toHaveStyle({ marginLeft: '96px' })
  })

  test('question nav receives chatCollapsed prop when chat collapses', () => {
    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Chat'))

    const questionNav = screen.getByTestId('question-nav')
    expect(questionNav).toHaveAttribute('data-chat-collapsed', 'true')
  })

  test('main content has zero margin on mobile', () => {
    // Mock mobile screen size
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 375
    })

    render(<BrowserRouter><QuizEditor {...defaultProps} /></BrowserRouter>)

    const mainContent = screen.getByTestId('main-content')
    expect(mainContent).toHaveStyle({ marginLeft: '0px' })
  })
})
