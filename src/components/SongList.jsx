export default function SongList({ songs, selectedId, onSelect }) {
  if (songs.length === 0) {
    return null
  }

  return (
    <ul className="song-list">
      {songs.map((song) => (
        <li key={song.id}>
          <button
            type="button"
            className={song.id === selectedId ? 'song-item selected' : 'song-item'}
            onClick={() => onSelect(song)}
          >
            {song.thumbnail && <img src={song.thumbnail} alt="" />}
            <span className="song-info">
              <span className="song-title">{song.title}</span>
              <span className="song-channel">{song.channel}</span>
            </span>
          </button>
        </li>
      ))}
    </ul>
  )
}
