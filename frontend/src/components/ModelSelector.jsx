import { useState, useEffect } from 'react'
import axios from 'axios'

const FALLBACK_PROVIDERS = [
  {
    id: 'groq',
    name: '⚡ Groq',
    models: [
      { id: 'llama-3.3-70b-versatile', name: 'Llama 3.3 70B' },
      { id: 'llama-3.1-8b-instant', name: 'Llama 3.1 8B Instant' },
      { id: 'mixtral-8x7b-32768', name: 'Mixtral 8x7B' },
      { id: 'gemma2-9b-it', name: 'Gemma2 9B' },
    ],
  },
  {
    id: 'gemini',
    name: '✨ Gemini',
    models: [
      { id: 'gemini-2.0-flash', name: 'Gemini 2.0 Flash' },
      { id: 'gemini-1.5-flash', name: 'Gemini 1.5 Flash' },
      { id: 'gemini-1.5-pro', name: 'Gemini 1.5 Pro' },
    ],
  },
]

export default function ModelSelector({ provider, model, onProviderChange, onModelChange }) {
  const [providers, setProviders] = useState(FALLBACK_PROVIDERS)

  useEffect(() => {
    axios.get('/api/models')
      .then(res => {
        if (res.data?.providers?.length > 0) {
          setProviders(res.data.providers)
        }
      })
      .catch(() => {}) // silently use fallback
  }, [])

  const currentProvider = providers.find(p => p.id === provider) || providers[0]

  const handleProviderChange = (pid) => {
    onProviderChange(pid)
    const prov = providers.find(p => p.id === pid)
    if (prov?.models?.length > 0) {
      onModelChange(prov.models[0].id)
    }
  }

  return (
    <div>
      <div className="provider-tabs">
        {providers.map(p => (
          <button
            key={p.id}
            className={`provider-tab ${provider === p.id ? 'active' : ''}`}
            onClick={() => handleProviderChange(p.id)}
          >
            {p.name}
          </button>
        ))}
      </div>
      <select
        className="glass-select"
        value={model}
        onChange={e => onModelChange(e.target.value)}
      >
        {currentProvider?.models?.map(m => (
          <option key={m.id} value={m.id}>{m.name}</option>
        ))}
      </select>
    </div>
  )
}
