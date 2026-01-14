/**
 * API Types for QuizBuilder Pro
 *
 * These types are generated from the OpenAPI specification.
 * To regenerate: npm run generate:types
 */

export interface HealthResponse {
  status: 'ok' | 'degraded'
  version: string
  timestamp: string
}

export interface Quiz {
  id: string
  title: string
  theme?: string
  created_at: string
  updated_at: string
  questions: Question[]
}

export interface QuizSummary {
  id: string
  title: string
  created_at: string
  question_count: number
}

export interface Question {
  id: string
  text: string
  explanation?: string
  answers: Answer[]
}

export interface Answer {
  id: string
  text: string
  is_correct: boolean
}

export interface CreateQuizRequest {
  title: string
  theme?: string
}

export interface Command {
  action: 'update_title' | 'update_theme' | 'add_question' | 'update_question' | 'delete_question' | 'reorder_questions'
  payload: Record<string, unknown>
}

export interface CommandResponse {
  success: boolean
  quiz: Quiz
  event_id: string
  message?: string
}

export interface AuditEvent {
  id: string
  quiz_id: string
  timestamp: string
  action_type: string
  payload: Record<string, unknown>
  snapshot_before?: Record<string, unknown>
  snapshot_after?: Record<string, unknown>
}

export interface ApiError {
  error: string
  message: string
  details?: Record<string, unknown>
}
