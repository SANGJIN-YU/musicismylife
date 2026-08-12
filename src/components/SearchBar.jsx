import { useState } from 'react'

export default function SearchBar({ onSearch, loading }) {
  const [query, setQuery] = useState('')

  function handleSubmit(event) {
    event.preventDefault()
    const trimmed = query.trim()
    if (trimmed) {
      onSearch(trimmed)
    }
  }

  return (
    <form className="search-bar" onSubmit={handleSubmit}>
      <input
        type="text"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="곡 제목을 입력하세요"
        aria-label="곡 제목 검색"
      />
      <button type="submit" disabled={loading}>
        {loading ? '검색 중...' : '검색'}
      </button>
    </form>
  )
}
