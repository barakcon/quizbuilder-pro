import { create } from 'zustand'
import { apiClient } from '../api/client'
import type { Quiz, QuizSummary, Command, AuditLogResponse } from '../api/types'

interface QuizStore {
  quizzes: QuizSummary[]
  currentQuiz: Quiz | null
  loading: boolean
  error: string | null
  history: AuditLogResponse | null
  historyLoading: boolean

  fetchQuizzes: () => Promise<void>
  createQuiz: (title: string) => Promise<Quiz>
  importQuiz: (data: unknown) => Promise<Quiz>
  fetchQuiz: (id: string) => Promise<void>
  executeCommand: (quizId: string, action: string, payload: unknown) => Promise<void>
  deleteQuiz: (id: string) => Promise<void>
  fetchHistory: (quizId: string) => Promise<void>
  rollbackToEvent: (quizId: string, eventId: string) => Promise<void>
  clearError: () => void
  addQuiz: (quiz: Quiz) => void
  updateQuiz: (quiz: Quiz) => void
}

export const useQuizStore = create<QuizStore>((set, get) => ({
  quizzes: [],
  currentQuiz: null,
  loading: false,
  error: null,
  history: null,
  historyLoading: false,

  fetchQuizzes: async () => {
    set({ loading: true, error: null })
    try {
      const data = await apiClient.listQuizzes()
      set({ quizzes: data.quizzes, loading: false })
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to fetch quizzes', loading: false })
    }
  },

  createQuiz: async (title) => {
    set({ loading: true, error: null })
    try {
      const quiz = await apiClient.createQuiz({ title })
      set({ quizzes: [...get().quizzes, { id: quiz.id, title: quiz.title, created_at: quiz.created_at, question_count: 0 }], loading: false })
      return quiz
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to create quiz', loading: false })
      throw err
    }
  },

  importQuiz: async (data) => {
    set({ loading: true, error: null })
    try {
      const quiz = await apiClient.importQuiz(data)
      set({
        quizzes: [...get().quizzes, {
          id: quiz.id,
          title: quiz.title,
          created_at: quiz.created_at,
          question_count: quiz.questions.length
        }],
        loading: false
      })
      return quiz
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to import quiz', loading: false })
      throw err
    }
  },

  fetchQuiz: async (id) => {
    set({ loading: true, error: null })
    try {
      const quiz = await apiClient.getQuiz(id)
      set({ currentQuiz: quiz, loading: false })
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to fetch quiz', loading: false })
    }
  },

  executeCommand: async (quizId, action, payload) => {
    set({ loading: true, error: null })
    try {
      // Combine action with payload for discriminated union
      const commandPayload = { action, ...(payload as Record<string, unknown>) }
      const response = await apiClient.executeCommand(quizId, { payload: commandPayload } as Command)
      set({ currentQuiz: response.quiz, loading: false })
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to execute command', loading: false })
      throw err
    }
  },

  deleteQuiz: async (id) => {
    set({ loading: true, error: null })
    try {
      await apiClient.deleteQuiz(id)
      set({
        quizzes: get().quizzes.filter(q => q.id !== id),
        currentQuiz: get().currentQuiz?.id === id ? null : get().currentQuiz,
        loading: false
      })
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to delete quiz', loading: false })
    }
  },

  fetchHistory: async (quizId) => {
    set({ historyLoading: true, error: null })
    try {
      const history = await apiClient.getHistory(quizId)
      set({ history, historyLoading: false })
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to fetch history', historyLoading: false })
    }
  },

  rollbackToEvent: async (quizId, eventId) => {
    set({ loading: true, error: null })
    try {
      await apiClient.rollbackQuiz(quizId, eventId)
      await get().fetchQuiz(quizId)
      await get().fetchHistory(quizId)
      set({ loading: false })
    } catch (err) {
      set({ error: err instanceof Error ? err.message : 'Failed to rollback', loading: false })
      throw err
    }
  },

  clearError: () => set({ error: null }),

  addQuiz: (quiz) => {
    set({
      quizzes: [
        ...get().quizzes,
        {
          id: quiz.id,
          title: quiz.title,
          created_at: quiz.created_at,
          question_count: quiz.questions.length,
        },
      ],
    })
  },

  updateQuiz: (quiz) => {
    set({ currentQuiz: quiz })
  },
}))
