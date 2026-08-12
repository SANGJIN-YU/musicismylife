export default function Player({ song }) {
  if (!song) {
    return (
      <div className="player player-empty">
        <p>재생할 곡을 선택하세요</p>
      </div>
    )
  }

  return (
    <div className="player">
      <iframe
        key={song.id}
        title={song.title}
        width="100%"
        height="280"
        src={`https://www.youtube.com/embed/${song.id}?autoplay=1`}
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
        allowFullScreen
      />
      <p className="now-playing">
        재생 중: <strong>{song.title}</strong> — {song.channel}
      </p>
    </div>
  )
}
