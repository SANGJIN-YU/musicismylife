import { useState } from 'react'
import SearchBar from './components/SearchBar.jsx'
import SongList from './components/SongList.jsx'
import Player from './components/Player.jsx'
import { searchSongs } from './api/youtube.js'

export default function App() {
  const [songs, setSongs] = useState([])
  const [selectedSong, setSelectedSong] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleSearch(query) {
    setLoading(true)
    setError(null)
    try {
      const results = await searchSongs(query)
      setSongs(results)
      setSelectedSong(null)
    } catch (err) {
      setError(err.message)
      setSongs([])
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="app">
      <h1>musicismylife</h1>
      <SearchBar onSearch={handleSearch} loading={loading} />
      {error && <p className="error">{error}</p>}
      <Player song={selectedSong} />
      <SongList songs={songs} selectedId={selectedSong?.id} onSelect={setSelectedSong} />
    </main>
  )
}
