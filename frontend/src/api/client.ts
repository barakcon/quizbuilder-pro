/**
 * API Client for QuizBuilder Pro
 *
 * Provides typed methods for interacting with the backend API.
 */

import type {
  HealthResponse,
  Quiz,
  QuizSummary,
  CreateQuizRequest,
  Command,
  CommandResponse,
  AuditLogResponse,
  AuditLogEntry,
  RollbackResponse,
  GenerateQuizRequest,
  GenerateQuizResponse,
  ChatRequest,
  ChatResponse,
  ChatHistoryResponse,
  UsageStats
} from './types'

const API_BASE_URL = '/api'

class ApiClient {
  private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ message: 'Unknown error' }))
      throw new Error(error.message || `HTTP ${response.status}`)
    }

    return response.json()
  }

  // System endpoints
  async health(): Promise<HealthResponse> {
    return this.request<HealthResponse>('/health')
  }

  // Quiz endpoints
  async createQuiz(data: CreateQuizRequest): Promise<Quiz> {
    return this.request<Quiz>('/quizzes', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async listQuizzes(): Promise<{ quizzes: QuizSummary[] }> {
    return this.request<{ quizzes: QuizSummary[] }>('/quizzes')
  }

  async getQuiz(id: string): Promise<Quiz> {
    return this.request<Quiz>(`/quizzes/${id}`)
  }

  async exportQuiz(id: string): Promise<unknown> {
    return this.request<unknown>(`/quizzes/${id}/export`)
  }

  async importQuiz(data: unknown): Promise<Quiz> {
    return this.request<Quiz>('/quizzes/import', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async executeCommand(quizId: string, command: Command): Promise<CommandResponse> {
    return this.request<CommandResponse>(`/quizzes/${quizId}/cmd`, {
      method: 'POST',
      body: JSON.stringify(command),
    })
  }

  async deleteQuiz(id: string): Promise<void> {
    await fetch(`${API_BASE_URL}/quizzes/${id}`, { method: 'DELETE' })
  }

  // History/Audit endpoints
  async getHistory(quizId: string, limit = 50): Promise<AuditLogResponse> {
    return this.request<AuditLogResponse>(`/quizzes/${quizId}/history?limit=${limit}`)
  }

  async getAuditEntry(quizId: string, eventId: string): Promise<AuditLogEntry> {
    return this.request<AuditLogEntry>(`/quizzes/${quizId}/history/${eventId}`)
  }

  async rollbackQuiz(quizId: string, eventId: string): Promise<RollbackResponse> {
    return this.request<RollbackResponse>(`/quizzes/${quizId}/rollback`, {
      method: 'POST',
      body: JSON.stringify({ event_id: eventId }),
    })
  }

  // Chat/AI endpoints
  async generateQuiz(data: GenerateQuizRequest): Promise<GenerateQuizResponse> {
    return this.request<GenerateQuizResponse>('/chat/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async chatWithQuiz(quizId: string, data: ChatRequest): Promise<ChatResponse> {
    return this.request<ChatResponse>(`/quizzes/${quizId}/chat`, {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async getChatHistory(quizId: string, limit = 50): Promise<ChatHistoryResponse> {
    return this.request<ChatHistoryResponse>(`/quizzes/${quizId}/chat/history?limit=${limit}`)
  }

  async getUsageStats(): Promise<UsageStats> {
    return this.request<UsageStats>('/usage/stats')
  }
}

export const apiClient = new ApiClient()
