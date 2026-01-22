import React, { useState } from 'react'
import { Modal } from './ui/Modal'
import { Input } from './ui/Input'
import { Button } from './ui/Button'
import { useQuizStore } from '../store/quizStore'

interface CreateQuizModalProps {
  isOpen: boolean
  onClose: () => void
  onSuccess?: (quizId: string) => void
}

export function CreateQuizModal({ isOpen, onClose, onSuccess }: CreateQuizModalProps) {
  const [title, setTitle] = useState('')
  const [error, setError] = useState<string | null>(null)
  const { createQuiz, loading } = useQuizStore()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    const trimmedTitle = title.trim()
    if (!trimmedTitle) {
      setError('Quiz title cannot be empty')
      return
    }

    try {
      const quiz = await createQuiz(trimmedTitle)
      setTitle('')
      setError(null)
      onClose()
      if (onSuccess) {
        onSuccess(quiz.id)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create quiz')
    }
  }

  const handleClose = () => {
    setTitle('')
    setError(null)
    onClose()
  }

  return (
    <Modal isOpen={isOpen} onClose={handleClose} title="Create New Quiz">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Input
          label="Quiz Title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Enter quiz title..."
          error={error || undefined}
          autoFocus
        />

        <div className="flex justify-end gap-3 pt-2">
          <Button type="button" variant="secondary" onClick={handleClose}>
            Cancel
          </Button>
          <Button type="submit" disabled={loading}>
            {loading ? 'Creating...' : 'Create Quiz'}
          </Button>
        </div>
      </form>
    </Modal>
  )
}
