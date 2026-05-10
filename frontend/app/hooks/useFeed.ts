'use client'

import useSWRInfinite from 'swr/infinite'
import type { FeedResponse } from '../types/feed'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const PAGE_SIZE = 20

const fetcher = (url: string) =>
  fetch(url).then((r) => {
    if (!r.ok) throw new Error(`API error ${r.status}`)
    return r.json()
  })

export function useFeed(source?: string) {
  const getKey = (pageIndex: number, previousPageData: FeedResponse | null) => {
    if (previousPageData && previousPageData.items.length === 0) return null
    const params = new URLSearchParams({
      page: String(pageIndex + 1),
      limit: String(PAGE_SIZE),
    })
    if (source) params.set('source', source)
    return `${API_URL}/api/feed?${params}`
  }

  const { data, error, size, setSize, isLoading } = useSWRInfinite<FeedResponse>(
    getKey,
    fetcher,
    { revalidateFirstPage: false }
  )

  const items = data ? data.flatMap((page) => page.items) : []
  const isLoadingMore = isLoading || (size > 0 && data && typeof data[size - 1] === 'undefined')
  const isEmpty = data?.[0]?.items.length === 0
  const isReachingEnd =
    isEmpty || (data !== undefined && data[data.length - 1]?.items.length < PAGE_SIZE)

  return {
    items,
    isLoading,
    isLoadingMore: !!isLoadingMore,
    isReachingEnd: !!isReachingEnd,
    error,
    loadMore: () => setSize(size + 1),
  }
}
