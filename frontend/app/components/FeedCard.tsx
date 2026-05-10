import Link from 'next/link'
import type { FeedItem } from '../types/feed'

interface FeedCardProps {
  item: FeedItem
}

function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime()
  const minutes = Math.floor(diff / 60_000)
  if (minutes < 60) return `${minutes}m ago`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}h ago`
  const days = Math.floor(hours / 24)
  return `${days}d ago`
}

const CATEGORY_LABELS: Record<string, string> = {
  github: 'GitHub',
  youtube: 'YouTube',
  reddit: 'Reddit',
  x: 'X',
  arxiv: 'arXiv',
  conference: 'Conference',
  llm_release: 'LLM Release',
  ai_product: 'AI Product',
  researcher: 'Researcher',
  linkedin: 'LinkedIn',
}

export default function FeedCard({ item }: FeedCardProps) {
  const label = CATEGORY_LABELS[item.category] ?? item.category
  const time = timeAgo(item.scraped_at)

  return (
    <article className="feed-card group">
      <div className="feed-card-meta">
        <span className="feed-card-badge">{label}</span>
        <span className="feed-card-time">{time}</span>
      </div>
      <Link
        href={item.url}
        target="_blank"
        rel="noopener noreferrer"
        className="feed-card-title"
      >
        {item.title}
      </Link>
      {item.summary && (
        <p className="feed-card-summary">{item.summary}</p>
      )}
    </article>
  )
}
