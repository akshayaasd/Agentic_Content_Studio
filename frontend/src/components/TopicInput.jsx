import { useState, useRef } from 'react'
import axios from 'axios'

export default function TopicInput({ value, onChange }) {
  const [recording, setRecording] = useState(false)
  const [transcribing, setTranscribing] = useState(false)
  const mediaRef = useRef(null)
  const chunksRef = useRef([])

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      chunksRef.current = []
      const mr = new MediaRecorder(stream)
      mr.ondataavailable = e => {
        if (e.data.size > 0) chunksRef.current.push(e.data)
      }
      mr.onstop = async () => {
        stream.getTracks().forEach(t => t.stop())
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
        setTranscribing(true)
        try {
          const fd = new FormData()
          fd.append('audio', blob, 'recording.webm')
          const res = await axios.post('/api/voice/transcribe', fd, {
            headers: { 'Content-Type': 'multipart/form-data' },
          })
          if (res.data?.text) {
            onChange(value ? value + ' ' + res.data.text : res.data.text)
          }
        } catch (err) {
          console.error('Transcription failed', err)
        } finally {
          setTranscribing(false)
        }
      }
      mr.start()
      mediaRef.current = mr
      setRecording(true)
    } catch (err) {
      console.error('Microphone access denied', err)
      alert('Microphone access is required for voice input.')
    }
  }

  const stopRecording = () => {
    if (mediaRef.current && mediaRef.current.state !== 'inactive') {
      mediaRef.current.stop()
    }
    setRecording(false)
  }

  const toggleRecording = () => {
    if (recording) stopRecording()
    else startRecording()
  }

  return (
    <div>
      <div className="topic-input-wrapper">
        <textarea
          className="glass-input topic-textarea"
          placeholder="Describe your topic or paste content to rewrite…"
          value={value}
          onChange={e => onChange(e.target.value)}
          rows={4}
        />
        <button
          className={`mic-button ${recording ? 'recording' : ''}`}
          onClick={toggleRecording}
          title={recording ? 'Stop recording' : 'Start voice input'}
          disabled={transcribing}
        >
          {transcribing ? (
            <span className="spinner" style={{ width: 14, height: 14 }} />
          ) : recording ? '⏹' : '🎙'}
        </button>
      </div>
      {recording && (
        <div className="recording-indicator">
          <div className="recording-dot" />
          Recording... click ⏹ to stop
        </div>
      )}
      {transcribing && (
        <div className="recording-indicator" style={{ color: 'var(--purple-light)' }}>
          <div className="spinner" style={{ width: 8, height: 8, borderTopColor: 'var(--purple-light)' }} />
          Transcribing audio…
        </div>
      )}
    </div>
  )
}
