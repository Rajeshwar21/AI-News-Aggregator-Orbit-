import FeedList from './components/FeedList'

export default function HomePage() {
  return (
    <>
      <header className="orbit-header" role="banner">
        <div className="mx-auto max-w-2xl px-4 py-3 flex items-center justify-between">
          <span
            className="text-sm font-semibold tracking-tight"
            style={{ color: 'var(--text-primary)' }}
          >
            Orbit
          </span>
          <span
            className="text-xs"
            style={{ color: 'var(--text-muted)' }}
          >
            Stay in orbit with AI
          </span>
        </div>
      </header>

      <main className="mx-auto w-full max-w-2xl px-4 py-6">
        <FeedList />
      </main>
    </>
  )
}
