import { useEffect, useRef, useState } from 'react'
import { loadYouTubeIframeApi } from '../lib/youtubeIframeApi.js'

export default function Player({ song }) {
  const containerRef = useRef(null)
  const playerRef = useRef(null)
  const [isReady, setIsReady] = useState(false)
  const [isPlaying, setIsPlaying] = useState(false)

  useEffect(() => {
    let cancelled = false

    loadYouTubeIframeApi().then((YT) => {
      if (cancelled || !containerRef.current) return
      playerRef.current = new YT.Player(containerRef.current, {
        height: '280',
        width: '100%',
        playerVars: { autoplay: 0 },
        events: {
          onReady: () => setIsReady(true),
          onStateChange: (event) => setIsPlaying(event.data === YT.PlayerState.PLAYING),
        },
      })
    })

    return () => {
      cancelled = true
      playerRef.current?.destroy()
      playerRef.current = null
    }
  }, [])

  useEffect(() => {
    if (!isReady || !song || !playerRef.current) return
    playerRef.current.loadVideoById(song.id)
  }, [song, isReady])

  function togglePlay() {
    if (!playerRef.current || !song) return
    if (isPlaying) {
      playerRef.current.pauseVideo()
    } else {
      playerRef.current.playVideo()
    }
  }

  return (
    <div className="player">
      <div ref={containerRef} className="player-frame" />
      <div className="player-controls">
        <button
          type="button"
          className="play-toggle"
          onClick={togglePlay}
          disabled={!song || !isReady}
        >
          {isPlaying ? '⏸ 일시정지' : '▶ 재생'}
        </button>
        <p className="now-playing">
          {song ? (
            <>
              <strong>{song.title}</strong> — {song.channel}
            </>
          ) : (
            '재생할 곡을 선택하세요'
          )}
        </p>
      </div>
    </div>
  )
}
