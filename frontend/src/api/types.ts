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
}

export interface Command {
  payload: Record<string, unknown>
}

export interface CommandResponse {
  success: boolean
  quiz: Quiz
  event_id: string
  message?: string
}

export interface QuizSnapshot {
  id: string
  title: string
  created_at: string
  updated_at: string
  questions: Question[]
}

export interface AuditLogEntry {
  event_id: string
  quiz_id: string
  timestamp: string
  action: string
  user_type: string
  payload: Record<string, unknown>
  snapshot_before: QuizSnapshot
  snapshot_after: QuizSnapshot
  message: string | null
}

export interface AuditLogResponse {
  quiz_id: string
  total_events: number
  events: AuditLogEntry[]
}

export interface RollbackRequest {
  event_id: string
}

export interface RollbackResponse {
  success: boolean
  quiz: Quiz
  rolled_back_to: string
  message: string
}

// Legacy type (can be removed in Phase 4)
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

export interface ChatMessage {
  id: string
  quiz_id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  tokens_used?: number
  isError?: boolean
}

export interface ChatRequest {
  message: string
}

export interface GenerateQuizRequest {
  prompt: string
}

export interface ChatResponse {
  message: string
  quiz: Quiz | null
  tokens_used: number
  cost_usd: number
  status: 'success' | 'partial' | 'error'
  errors: string[]
}

export interface GenerateQuizResponse {
  quiz: Quiz
  tokens_used: number
  cost_usd: number
  status: 'success' | 'error'
  errors: string[]
}

export interface ChatHistoryResponse {
  quiz_id: string
  messages: ChatMessage[]
  total_prompts: number
}

export interface UsageStats {
  total_prompts: number
  total_tokens: number
  total_cost_usd: number
}
