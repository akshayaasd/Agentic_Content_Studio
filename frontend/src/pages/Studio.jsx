import { useState, useEffect, useRef, useCallback } from 'react'
import axios from 'axios'

import ToolSelector from '../components/ToolSelector'
import ModelSelector from '../components/ModelSelector'
import TopicInput from '../components/TopicInput'
import GenerateButton from '../components/GenerateButton'
import ProgressStream from '../components/ProgressStream'
import ContentOutput from '../components/ContentOutput'
import ImageOutput from '../components/ImageOutput'
import AudioPlayer from '../components/AudioPlayer'

/* ── Helpers ────────────────────────────────────────────── */
function getOrCreateSessionId() {
  let id = localStorage.getItem('acs_session_id')
  if (!id) {
    id = 'sess_' + Math.random().toString(36).slice(2, 10) + '_' + Date.now()
    localStorage.setItem('acs_session_id', id)
  }
  return id
}

function Toast({ message, type, onClose }) {
  useEffect(() => {
    const t = setTimeout(onClose, 3500)
    return () => clearTimeout(t)
  }, [onClose])
  return (
    <div className={`toast ${type}`}>
      {type === 'success' ? '✅' : '⚠️'} {message}
    </div>
  )
}

export default function Studio() {
  // Form state
  const [tool, setTool] = useState('article')
  const [provider, setProvider] = useState('groq')
  const [model, setModel] = useState('llama-3.3-70b-versatile')
  const [topic, setTopic] = useState('')

  // Generation state
  const [loading, setLoading] = useState(false)
  const [currentStage, setCurrentStage] = useState(null)
  const [stageMessages, setStageMessages] = useState({})
  const [research, setResearch] = useState(null)
  const [content, setContent] = useState(null)
  const [imageBase64, setImageBase64] = useState(null)
  const [audioBase64, setAudioBase64] = useState(null)
  const [toast, setToast] = useState(null)

  const sessionId = useRef(getOrCreateSessionId())
  const abortRef = useRef(null)

  const showToast = (message, type = 'success') => {
    setToast({ message, type })
  }

  const parseSSELine = useCallback((line, setStage, setMsgs, setRes, setContent, setImg) => {
    if (!line.startsWith('data: ')) return
    const jsonStr = line.slice(6).trim()
    if (!jsonStr || jsonStr === '[DONE]') return
    try {
      const event = JSON.parse(jsonStr)
      const { stage, message, content, image_base64, research, audio_base64 } = event

      if (stage) setStage(stage)
      if (message) {
        setMsgs(prev => ({ ...prev, [stage]: message }))
      }
      if (research) setRes(research)
      if (content) setContent(content)
      if (image_base64) setImg(image_base64)
      if (audio_base64) setAudioBase64(audio_base64)
    } catch {}
  }, [])

  const handleGenerate = async () => {
    if (!topic.trim()) {
      showToast('Please enter a topic first.', 'error')
      return
    }
    // Reset state
    setLoading(true)
    setCurrentStage(null)
    setStageMessages({})
    setResearch(null)
    setContent(null)
    setImageBase64(null)
    setAudioBase64(null)

    const payload = {
      topic: topic.trim(),
      tool_type: tool,
      provider,
      model_id: model,
      session_id: sessionId.current,
    }

    const controller = new AbortController()
    abortRef.current = controller

    try {
      const response = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        signal: controller.signal,
      })

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder('utf-8')
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() // keep incomplete line

        for (const line of lines) {
          parseSSELine(
            line,
            setCurrentStage,
            setStageMessages,
            setResearch,
            setContent,
            setImageBase64,
          )
        }
      }

      // Process remaining buffer
      if (buffer) {
        parseSSELine(buffer, setCurrentStage, setStageMessages, setResearch, setContent, setImageBase64)
      }

      setCurrentStage('done')
      showToast('Content generated successfully!', 'success')

      // Fetch TTS if content is ready
    } catch (err) {
      if (err.name === 'AbortError') {
        showToast('Generation cancelled.', 'error')
      } else {
        console.error('Generation error:', err)
        showToast('Generation failed. Is the backend running?', 'error')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleStop = () => {
    abortRef.current?.abort()
    setLoading(false)
  }

  // Fetch TTS when content is final
  useEffect(() => {
    if (!content || loading) return
    const fetchTTS = async () => {
      try {
        const res = await axios.post('/api/voice/tts', { text: content.slice(0, 1000) })
        if (res.data?.audio_base64) {
          setAudioBase64(res.data.audio_base64)
        }
      } catch {
        // TTS is optional
      }
    }
    fetchTTS()
  }, [content, loading])

  const hasOutput = currentStage || content || imageBase64

  return (
    <div className="studio-page">
      <div style={{ maxWidth: 1400, margin: '0 auto' }}>
        <div className="studio-header">
          <div>
            <h1 className="studio-title">
              ✦ <span className="gradient-text">Content Studio</span>
            </h1>
            <p className="studio-subtitle">
              Configure your agent pipeline and generate stunning content in seconds
            </p>
          </div>
          <div className="session-badge">
            🔑 Session: <strong style={{ color: 'var(--purple-light)' }}>{sessionId.current.slice(0, 12)}…</strong>
          </div>
        </div>

        {/* Overview strip */}
        {(content || loading) && (
          <div className="overview-strip" style={{ marginBottom: 16 }}>
            <div className="overview-chip">
              Tool: <span>{tool}</span>
            </div>
            <div className="overview-chip">
              Provider: <span>{provider}</span>
            </div>
            <div className="overview-chip">
              Model: <span>{model}</span>
            </div>
          </div>
        )}

        <div className="studio-layout">
          {/* ── Left Panel ── */}
          <aside className="left-panel">
            <div className="panel-section glass-card">
              <div className="panel-section-title">Content Tool</div>
              <ToolSelector selected={tool} onChange={setTool} />
            </div>

            <div className="panel-section glass-card">
              <div className="panel-section-title">AI Model</div>
              <ModelSelector
                provider={provider}
                model={model}
                onProviderChange={setProvider}
                onModelChange={setModel}
              />
            </div>

            <div className="panel-section glass-card">
              <div className="panel-section-title">Your Topic</div>
              <TopicInput value={topic} onChange={setTopic} />
            </div>

            <div style={{ display: 'flex', gap: 10 }}>
              <GenerateButton
                onClick={handleGenerate}
                loading={loading}
                disabled={!topic.trim()}
              />
              {loading && (
                <button
                  className="btn-ghost"
                  onClick={handleStop}
                  style={{ flexShrink: 0, borderColor: 'rgba(239,68,68,0.4)', color: '#fca5a5' }}
                >
                  ⏹ Stop
                </button>
              )}
            </div>
          </aside>

          {/* ── Right Panel ── */}
          <div className="right-panel">
            {!hasOutput ? (
              /* Empty state */
              <div className="glass-card" style={{ padding: '80px 40px', textAlign: 'center' }}>
                <div style={{ fontSize: 72, marginBottom: 24, filter: 'grayscale(0.3)' }}>✦</div>
                <h2 style={{ fontSize: 28, fontWeight: 800, marginBottom: 12, letterSpacing: '-0.03em' }}>
                  Ready to <span className="gradient-text">generate</span>
                </h2>
                <p style={{ color: 'var(--text-secondary)', maxWidth: 380, margin: '0 auto', lineHeight: 1.7 }}>
                  Choose your tool, pick a model, type or speak your topic, then hit
                  <strong style={{ color: 'var(--purple-light)' }}> Generate Content</strong>.
                </p>
                <div className="divider" style={{ margin: '32px auto', maxWidth: 200 }} />
                <div style={{ display: 'flex', justifyContent: 'center', gap: 16, flexWrap: 'wrap' }}>
                  {['🔍 Research', '✍️ Write', '✨ Edit', '🖼️ Image', '🎧 Audio'].map(step => (
                    <span key={step} style={{
                      padding: '6px 14px',
                      background: 'rgba(124,58,237,0.1)',
                      border: '1px solid rgba(124,58,237,0.2)',
                      borderRadius: 50,
                      fontSize: 13,
                      color: 'var(--purple-light)',
                      fontWeight: 500,
                    }}>{step}</span>
                  ))}
                </div>
              </div>
            ) : (
              <>
                {currentStage && (
                  <ProgressStream
                    currentStage={currentStage}
                    stageMessages={stageMessages}
                    research={research}
                  />
                )}
                <ContentOutput content={content} />
                {imageBase64 && <ImageOutput imageBase64={imageBase64} />}
                {audioBase64 && <AudioPlayer audioBase64={audioBase64} />}
              </>
            )}
          </div>
        </div>
      </div>

      {toast && (
        <Toast
          message={toast.message}
          type={toast.type}
          onClose={() => setToast(null)}
        />
      )}
    </div>
  )
}
