import { useEffect, useRef, useState } from 'react'

interface QuickMenuProps {
  onHistory: () => void
  onExport: () => void
  onDelete: () => void
}

export function QuickMenu({ onHistory, onExport, onDelete }: QuickMenuProps) {
  const [isOpen, setIsOpen] = useState(false)
  const menuRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false)
      }
    }

    if (isOpen) {
      document.addEventListener('click', handleClickOutside)
    }

    return () => {
      document.removeEventListener('click', handleClickOutside)
    }
  }, [isOpen])

  const handleMenuClick = (action: () => void) => {
    action()
    setIsOpen(false)
  }

  return (
    <div className="relative" ref={menuRef}>
      <button
        onClick={(e) => {
          e.stopPropagation()
          setIsOpen(!isOpen)
        }}
        className="px-4 py-2.5 text-sm font-medium text-slate-600 bg-slate-50 border border-slate-200 rounded-lg hover:bg-slate-100"
      >
        ⋮ Menu
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-slate-200 py-1 z-50">
          <button
            onClick={() => handleMenuClick(onHistory)}
            className="w-full text-left px-4 py-2 hover:bg-slate-50 text-sm text-gray-700 flex items-center gap-2"
          >
            ⏱️ History
          </button>
          <button
            onClick={() => handleMenuClick(onExport)}
            className="w-full text-left px-4 py-2 hover:bg-slate-50 text-sm text-gray-700 flex items-center gap-2"
          >
            ⤓ Export
          </button>
          <button
            onClick={() => handleMenuClick(onDelete)}
            className="w-full text-left px-4 py-2 hover:bg-red-50 text-red-700 text-sm flex items-center gap-2"
          >
            🗑️ Delete Quiz
          </button>
        </div>
      )}
    </div>
  )
}
