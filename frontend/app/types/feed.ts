export interface FeedItem {
  id: number
  title: string
  url: string
  summary: string | null
  category: string
  source_name: string
  published_at: string | null
  scraped_at: string
  user_rating: 'up' | 'down' | null
}

export interface FeedResponse {
  items: FeedItem[]
  total: number
  page: number
  limit: number
  pages: number
}
