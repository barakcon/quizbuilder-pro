import { render, screen, fireEvent } from '@testing-library/react'
import { vi } from 'vitest'
import { QuestionNav } from '../QuestionNav'

describe('QuestionNav Component', () => {

  const mockQuestions = [
    { id: 'q1', text: 'What is React?', answers: [], explanation: '' },
    { id: 'q2', text: 'What is TypeScript?', answers: [], explanation: '' },
    { id: 'q3', text: 'What is Jest?', answers: [], explanation: '' }
  ]

  const defaultProps = {
    questions: mockQuestions,
    activeQuestionId: 'q1',
    onQuestionClick: vi.fn()
  }

  beforeEach(() => {
    vi.clearAllMocks()
  })

  test('renders all questions', () => {
    render(<QuestionNav {...defaultProps} />)

    expect(screen.getByText(/What is React?/i)).toBeInTheDocument()
    expect(screen.getByText(/What is TypeScript?/i)).toBeInTheDocument()
    expect(screen.getByText(/What is Jest?/i)).toBeInTheDocument()
  })

  test('displays correct question count', () => {
    render(<QuestionNav {...defaultProps} />)

    expect(screen.getByText(/Questions \(3\)/i)).toBeInTheDocument()
  })

  test('renders collapsed icon bar when collapsed prop is true', () => {
    render(<QuestionNav {...defaultProps} collapsed={true} />)

    expect(screen.queryByText(/What is React?/i)).not.toBeInTheDocument()
    expect(screen.getByTitle(/Questions/i)).toBeInTheDocument()
  })

  test('shows question count in collapsed state', () => {
    render(<QuestionNav {...defaultProps} collapsed={true} />)

    expect(screen.getByText('3')).toBeInTheDocument()
  })

  test('calls onQuestionClick when question clicked', () => {
    render(<QuestionNav {...defaultProps} />)

    const question = screen.getByText(/What is TypeScript?/i)
    fireEvent.click(question)

    expect(defaultProps.onQuestionClick).toHaveBeenCalledWith('q2')
  })

  test('calls onCollapse when collapse button clicked', () => {
    const onCollapse = vi.fn()
    render(<QuestionNav {...defaultProps} onCollapse={onCollapse} />)

    const collapseBtn = screen.getByTitle(/Collapse/i)
    fireEvent.click(collapseBtn)

    expect(onCollapse).toHaveBeenCalledTimes(1)
  })

  test('calls onExpand when expand button clicked in collapsed state', () => {
    const onExpand = vi.fn()
    render(<QuestionNav {...defaultProps} collapsed={true} onExpand={onExpand} />)

    const expandBtn = screen.getByTitle(/Questions/i)
    fireEvent.click(expandBtn)

    expect(onExpand).toHaveBeenCalledTimes(1)
  })

  test('has correct position when chatCollapsed is false', () => {
    const { container } = render(<QuestionNav {...defaultProps} chatCollapsed={false} />)

    const nav = container.firstChild as HTMLElement
    expect(nav.className).toContain('left-96')
  })

  test('has correct position when chatCollapsed is true', () => {
    const { container } = render(<QuestionNav {...defaultProps} chatCollapsed={true} />)

    const nav = container.firstChild as HTMLElement
    expect(nav.className).toContain('left-12')
  })
})
