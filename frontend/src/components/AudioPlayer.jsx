import { useState, useRef, useEffect } from 'react'

function formatTime(sec) {
  if (!isFinite(sec)) return '0:00'
  const m = Math.floor(sec / 60)
  const s = Math.floor(sec % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
}

export default function AudioPlayer({ audioBase64 }) {
  const audioRef = useRef(null)
  const [playing, setPlaying] = useState(false)
  const [currentTime, setCurrentTime] = useState(0)
  const [duration, setDuration] = useState(0)
  const [volume, setVolume] = useState(1)

  const src = audioBase64
    ? audioBase64.startsWith('data:')
      ? audioBase64
      : `data:audio/mp3;base64,${audioBase64}`
    : null

  useEffect(() => {
    setPlaying(false)
    setCurrentTime(0)
    setDuration(0)
  }, [audioBase64])

  const togglePlay = () => {
    const audio = audioRef.current
    if (!audio) return
    if (playing) {
      audio.pause()
      setPlaying(false)
    } else {
      audio.play().then(() => setPlaying(true)).catch(() => {})
    }
  }

  const onTimeUpdate = () => {
    setCurrentTime(audioRef.current?.currentTime || 0)
  }

  const onLoadedMetadata = () => {
    setDuration(audioRef.current?.duration || 0)
  }

  const onEnded = () => setPlaying(false)

  const onSeek = (e) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const ratio = (e.clientX - rect.left) / rect.width
    if (audioRef.current) {
      audioRef.current.currentTime = ratio * duration
    }
  }

  const onVolumeChange = (e) => {
    const v = parseFloat(e.target.value)
    setVolume(v)
    if (audioRef.current) audioRef.current.volume = v
  }

  if (!audioBase64) return null

  const progress = duration > 0 ? (currentTime / duration) * 100 : 0

  return (
    <div className="audio-container glass-card">
      <div className="output-header" style={{ marginBottom: 16 }}>
        <div className="output-title">🎧 Text-to-Speech Audio</div>
      </div>
      <div className="audio-player">
        <audio
          ref={audioRef}
          src={src}
          onTimeUpdate={onTimeUpdate}
          onLoadedMetadata={onLoadedMetadata}
          onEnded={onEnded}
          preload="metadata"
        />
        <div className="audio-controls">
          <button className="audio-play-btn" onClick={togglePlay}>
            {playing ? '⏸' : '▶'}
          </button>
          <div className="audio-progress-area">
            <div className="audio-time">
              <span>{formatTime(currentTime)}</span>
              <span>{formatTime(duration)}</span>
            </div>
            <div className="audio-progress-bar" onClick={onSeek}>
              <div className="audio-progress-fill" style={{ width: `${progress}%` }} />
            </div>
          </div>
        </div>
        <div className="audio-volume">
          <span>{volume === 0 ? '🔇' : volume < 0.5 ? '🔉' : '🔊'}</span>
          <input
            className="volume-slider"
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={volume}
            onChange={onVolumeChange}
          />
          <span>{Math.round(volume * 100)}%</span>
        </div>
      </div>
    </div>
  )
}
