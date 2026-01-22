import { useEffect } from 'react'
import { useUsageStore } from '../store/usageStore'

export function UsageStats() {
  const { totalPrompts, totalTokens, totalCost, fetchStats } = useUsageStore()

  useEffect(() => {
    fetchStats()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const formatTokens = (tokens: number): string => {
    if (tokens >= 1000) {
      return `${(tokens / 1000).toFixed(1)}K`
    }
    return tokens.toString()
  }

  return (
    <div className="text-sm text-gray-600">
      <span className="font-medium">{totalPrompts}</span> prompts •{' '}
      <span className="font-medium">{formatTokens(totalTokens)}</span> tokens •{' '}
      <span className="font-medium">${totalCost.toFixed(4)}</span>
    </div>
  )
}
