'use client'

import { useEffect, useRef, useCallback } from 'react'
import FeedCard from './FeedCard'
import FeedSkeleton from './FeedSkeleton'
import { useFeed } from '../hooks/useFeed'

export default function FeedList() {
  const { items, isLoading, isLoadingMore, isReachingEnd, error, loadMore } = useFeed()
  const sentinelRef = useRef<HTMLDivElement>(null)

  const handleIntersect = useCallback(
    (entries: IntersectionObserverEntry[]) => {
      if (entries[0].isIntersecting && !isLoadingMore && !isReachingEnd) {
        loadMore()
      }
    },
    [isLoadingMore, isReachingEnd, loadMore]
  )

  useEffect(() => {
    const el = sentinelRef.current
    if (!el) return
    const observer = new IntersectionObserver(handleIntersect, { rootMargin: '300px' })
    observer.observe(el)
    return () => observer.disconnect()
  }, [handleIntersect])

  if (isLoading) {
    return (
      <div className="feed-list" role="status" aria-label="Loading feed">
        {Array.from({ length: 8 }).map((_, i) => (
          <FeedSkeleton key={i} />
        ))}
      </div>
    )
  }

  if (error) {
    return (
      <div className="py-16 text-center" role="alert">
        <p className="text-[#ef4444] text-sm">Could not reach the API. Is the backend running?</p>
        <p className="text-[#525252] text-xs mt-1">Expected at http://localhost:8000</p>
      </div>
    )
  }

  if (items.length === 0) {
    return (
      <div className="py-16 text-center">
        <p className="text-[#525252] text-sm">No items yet.</p>
        <p className="text-[#404040] text-xs mt-1">
          POST /api/scrape to fetch the latest AI updates.
        </p>
      </div>
    )
  }

  return (
    <div>
      <div className="feed-list" aria-label="AI feed">
        {items.map((item) => (
          <FeedCard key={item.id} item={item} />
        ))}
      </div>

      {isLoadingMore && (
        <div className="mt-3 space-y-3" aria-label="Loading more" role="status">
          {Array.from({ length: 3 }).map((_, i) => (
            <FeedSkeleton key={i} />
          ))}
        </div>
      )}

      {isReachingEnd && items.length > 0 && (
        <p className="py-12 text-center text-[#404040] text-xs tracking-widest uppercase">
          All caught up
        </p>
      )}

      {!isReachingEnd && <div ref={sentinelRef} className="h-4" aria-hidden="true" />}
    </div>
  )
}
