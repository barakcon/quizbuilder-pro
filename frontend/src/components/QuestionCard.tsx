import { useState } from 'react'
import { Card } from './ui/Card'
import { Input } from './ui/Input'
import { Button } from './ui/Button'
import { IconButton } from './ui/IconButton'
import type { Question, Answer } from '../api/types'

interface QuestionCardProps {
  question?: Question
  questionNumber?: number
  onSave: (question: Omit<Question, 'id'> & { id?: string }) => Promise<void>
  onDelete?: () => void
  onCancel?: () => void
}

export function QuestionCard({
  question,
  questionNumber,
  onSave,
  onDelete,
  onCancel,
}: QuestionCardProps) {
  // CRITICAL: Pre-populate 4 answer slots for new questions
  const [text, setText] = useState(question?.text || '')
  const [explanation, setExplanation] = useState(question?.explanation || '')
  const [answers, setAnswers] = useState<Answer[]>(
    question?.answers || [
      { id: crypto.randomUUID(), text: '', is_correct: false },
      { id: crypto.randomUUID(), text: '', is_correct: false },
      { id: crypto.randomUUID(), text: '', is_correct: false },
      { id: crypto.randomUUID(), text: '', is_correct: false },
    ]
  )
  const [errors, setErrors] = useState<string[]>([])
  const [saving, setSaving] = useState(false)

  const validate = (): boolean => {
    const newErrors: string[] = []

    if (!text.trim()) {
      newErrors.push('Question text is required')
    }

    // Check all 4 answers have text
    const emptyAnswers = answers.filter((a) => !a.text.trim())
    if (emptyAnswers.length > 0) {
      newErrors.push('All 4 answers must have text')
    }

    // Check exactly 1 correct answer
    const correctCount = answers.filter((a) => a.is_correct).length
    if (correctCount !== 1) {
      newErrors.push('Must select exactly 1 correct answer')
    }

    setErrors(newErrors)
    return newErrors.length === 0
  }

  const handleSave = async () => {
    if (!validate()) return

    setSaving(true)
    try {
      await onSave({
        id: question?.id,
        text: text.trim(),
        explanation: explanation.trim() || undefined,
        answers: answers.map((a) => ({
          id: a.id, // CRITICAL: Preserve existing IDs
          text: a.text.trim(),
          is_correct: a.is_correct,
        })),
      })
      setErrors([])
    } catch (err) {
      setErrors([err instanceof Error ? err.message : 'Failed to save question'])
    } finally {
      setSaving(false)
    }
  }

  const updateAnswer = (index: number, field: 'text' | 'is_correct', value: string | boolean) => {
    const newAnswers = [...answers]
    if (field === 'is_correct') {
      // Radio button behavior: uncheck others
      newAnswers.forEach((a, i) => {
        a.is_correct = i === index ? (value as boolean) : false
      })
    } else {
      newAnswers[index]!.text = value as string
    }
    setAnswers(newAnswers)
  }

  return (
    <Card className="relative">
      {questionNumber && (
        <div className="absolute -left-3 -top-3 bg-primary-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-semibold">
          {questionNumber}
        </div>
      )}

      <div className="space-y-4">
        {/* Question Text */}
        <Input
          label="Question"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Enter your question..."
        />

        {/* Fixed 4-answer layout - NO add/delete buttons */}
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">
            Answers (select the correct one)
          </label>
          <div className="space-y-2">
            {answers.map((answer, index) => (
              <div key={answer.id} className="flex gap-2 items-start">
                <input
                  type="radio"
                  checked={answer.is_correct}
                  onChange={() => updateAnswer(index, 'is_correct', true)}
                  className="mt-3 w-4 h-4 text-primary-600 focus:ring-primary-500"
                />
                <Input
                  value={answer.text}
                  onChange={(e) => updateAnswer(index, 'text', e.target.value)}
                  placeholder={`Answer ${index + 1}`}
                  className={answer.is_correct ? 'border-2 border-green-500 bg-green-50/50' : ''}
                />
              </div>
            ))}
          </div>
        </div>

        {/* Optional Explanation */}
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Explanation (optional)
          </label>
          <textarea
            value={explanation}
            onChange={(e) => setExplanation(e.target.value)}
            placeholder="Explain why this is the correct answer..."
            rows={2}
            className="w-full px-4 py-2 border border-slate-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-slate-900 placeholder:text-slate-400"
          />
        </div>

        {/* Validation Errors */}
        {errors.length > 0 && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-3">
            {errors.map((err, i) => (
              <p key={i} className="text-red-600 text-sm">
                • {err}
              </p>
            ))}
          </div>
        )}

        {/* Actions */}
        <div className="flex justify-between items-center pt-2">
          <div>
            {onDelete && (
              <IconButton variant="danger" onClick={onDelete}>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </IconButton>
            )}
          </div>
          <div className="flex gap-2">
            {onCancel && (
              <Button type="button" variant="secondary" onClick={onCancel}>
                Cancel
              </Button>
            )}
            <Button onClick={handleSave} disabled={saving}>
              {saving ? 'Saving...' : 'Save Question'}
            </Button>
          </div>
        </div>
      </div>
    </Card>
  )
}
