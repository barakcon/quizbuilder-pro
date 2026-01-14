/**
 * API Client for QuizBuilder Pro
 *
 * Provides typed methods for interacting with the backend API.
 */

import type { HealthResponse } from './types'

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

  // Quiz endpoints (to be implemented in Phase 1)
  // async createQuiz(data: CreateQuizRequest): Promise<Quiz> { ... }
  // async getQuiz(id: string): Promise<Quiz> { ... }
  // async listQuizzes(): Promise<QuizSummary[]> { ... }
  // async executeCommand(quizId: string, command: Command): Promise<CommandResponse> { ... }
}

export const apiClient = new ApiClient()
