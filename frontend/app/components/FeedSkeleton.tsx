export default function FeedSkeleton() {
  return (
    <div className="feed-card animate-pulse" aria-hidden="true">
      <div className="feed-card-meta">
        <div className="h-3 w-14 rounded bg-[#1f1f1f]" />
        <div className="h-3 w-8 rounded bg-[#1a1a1a]" />
      </div>
      <div className="mt-2 h-4 w-3/4 rounded bg-[#1f1f1f]" />
      <div className="mt-3 space-y-1.5">
        <div className="h-3 w-full rounded bg-[#1a1a1a]" />
        <div className="h-3 w-5/6 rounded bg-[#1a1a1a]" />
      </div>
    </div>
  )
}
