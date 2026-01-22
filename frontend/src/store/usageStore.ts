import { create } from 'zustand'
import { apiClient } from '../api/client'

interface UsageState {
  totalPrompts: number
  totalTokens: number
  totalCost: number
  incrementPrompts: () => void
  addTokens: (tokens: number) => void
  addCost: (cost: number) => void
  fetchStats: () => Promise<void>
}

export const useUsageStore = create<UsageState>((set) => ({
  totalPrompts: 0,
  totalTokens: 0,
  totalCost: 0,

  incrementPrompts: () => set((state) => ({ totalPrompts: state.totalPrompts + 1 })),

  addTokens: (tokens: number) => set((state) => ({ totalTokens: state.totalTokens + tokens })),

  addCost: (cost: number) => set((state) => ({ totalCost: state.totalCost + cost })),

  fetchStats: async () => {
    try {
      const stats = await apiClient.getUsageStats()
      set({
        totalPrompts: stats.total_prompts,
        totalTokens: stats.total_tokens,
        totalCost: stats.total_cost_usd,
      })
    } catch (error) {
      console.error('Failed to fetch usage stats:', error)
    }
  },
}))
