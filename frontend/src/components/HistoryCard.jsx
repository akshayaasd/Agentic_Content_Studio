import axios from 'axios'

const TOOL_STYLES = {
  article: 'tool-article',
  blog: 'tool-blog',
  rewrite: 'tool-rewrite',
  paragraph: 'tool-paragraph',
}

const TOOL_LABELS = {
  article: '📰 Article',
  blog: '✍️ Blog',
  rewrite: '🔄 Rewrite',
  paragraph: '📝 Paragraph',
}

function timeAgo(dateStr) {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins}m ago`
  const hrs = Math.floor(mins / 60)
  if (hrs < 24) return `${hrs}h ago`
  return `${Math.floor(hrs / 24)}d ago`
}

export default function HistoryCard({ item, onDelete }) {
  const handleDelete = async () => {
    if (!confirm('Delete this history item?')) return
    try {
      await axios.delete(`/api/history/${item.id}`)
      onDelete(item.id)
    } catch (err) {
      console.error('Failed to delete', err)
    }
  }

  const toolClass = TOOL_STYLES[item.tool_type] || 'tool-article'
  const toolLabel = TOOL_LABELS[item.tool_type] || item.tool_type

  const imgSrc = item.image_base64
    ? (item.image_base64.startsWith('data:')
       ? item.image_base64
       : `data:image/png;base64,${item.image_base64}`)
    : null

  const contentPreview = item.content
    ? item.content.replace(/[#*`>_]/g, '').substring(0, 180) + '…'
    : 'No preview available.'

  return (
    <div className="history-card glass-card">
      <div className="history-card-header">
        <span className={`history-card-tool ${toolClass}`}>{toolLabel}</span>
        <button className="history-card-delete" onClick={handleDelete} title="Delete">✕</button>
      </div>

      <div className="history-card-topic">{item.topic || 'Untitled'}</div>
      <div className="history-card-preview">{contentPreview}</div>

      <div className="history-card-footer">
        <div className="history-card-meta">
          <span className="history-card-model">{item.model_id || item.provider}</span>
          <span>·</span>
          <span>{timeAgo(item.created_at)}</span>
        </div>
        {imgSrc && (
          <img
            className="history-img-thumb"
            src={imgSrc}
            alt="thumbnail"
          />
        )}
      </div>
    </div>
  )
}
