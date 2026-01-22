import { render, screen, fireEvent } from '@testing-library/react'
import { vi } from 'vitest'
import { QuickMenu } from '../QuickMenu'

describe('QuickMenu Component', () => {

  const mockHandlers = {
    onHistory: vi.fn(),
    onExport: vi.fn(),
    onDelete: vi.fn()
  }

  beforeEach(() => {
    vi.clearAllMocks()
  })

  test('menu is hidden by default', () => {
    render(<QuickMenu {...mockHandlers} />)

    expect(screen.queryByText('History')).not.toBeInTheDocument()
    expect(screen.queryByText('Export')).not.toBeInTheDocument()
    expect(screen.queryByText('Delete Quiz')).not.toBeInTheDocument()
  })

  test('menu opens when button clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    const menuButton = screen.getByText(/Menu/i)
    fireEvent.click(menuButton)

    expect(screen.getByText(/History/i)).toBeInTheDocument()
    expect(screen.getByText(/Export/i)).toBeInTheDocument()
    expect(screen.getByText(/Delete Quiz/i)).toBeInTheDocument()
  })

  test('menu closes when clicking outside', () => {
    render(<QuickMenu {...mockHandlers} />)

    // Open menu
    fireEvent.click(screen.getByText(/Menu/i))
    expect(screen.getByText(/History/i)).toBeInTheDocument()

    // Click outside (document body)
    fireEvent.click(document.body)
    expect(screen.queryByText(/History/i)).not.toBeInTheDocument()
  })

  test('calls onHistory when History clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    fireEvent.click(screen.getByText(/Menu/i))
    fireEvent.click(screen.getByText(/History/i))

    expect(mockHandlers.onHistory).toHaveBeenCalledTimes(1)
  })

  test('calls onExport when Export clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    fireEvent.click(screen.getByText(/Menu/i))
    fireEvent.click(screen.getByText(/Export/i))

    expect(mockHandlers.onExport).toHaveBeenCalledTimes(1)
  })

  test('calls onDelete when Delete clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    fireEvent.click(screen.getByText(/Menu/i))
    fireEvent.click(screen.getByText(/Delete Quiz/i))

    expect(mockHandlers.onDelete).toHaveBeenCalledTimes(1)
  })
})
