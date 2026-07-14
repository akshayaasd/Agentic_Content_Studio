import { useState } from 'react'

function markdownToHtml(md) {
  if (!md) return ''
  let html = md
  // Headings
  html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>')
  html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>')
  html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>')
  // Bold
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  // Italic
  html = html.replace(/\*(.+?)\*/g, '<em>$1</em>')
  // Code
  html = html.replace(/`(.+?)`/g, '<code>$1</code>')
  // Blockquote
  html = html.replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>')
  // Unordered list
  html = html.replace(/^[-*] (.+)$/gm, '<li>$1</li>')
  html = html.replace(/(<li>.*<\/li>\n?)+/g, (m) => `<ul>${m}</ul>`)
  // Ordered list
  html = html.replace(/^\d+\. (.+)$/gm, '<li>$1</li>')
  // Line breaks → paragraphs
  html = html.split(/\n\n+/).map(block => {
    if (/^<(h[1-6]|ul|ol|blockquote|li)/.test(block.trim())) return block
    return `<p>${block.replace(/\n/g, '<br/>')}</p>`
  }).join('\n')

  return html
}

export default function ContentOutput({ content }) {
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    navigator.clipboard.writeText(content || '')
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleDownload = () => {
    const blob = new Blob([content || ''], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'generated-content.md'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="output-container glass-card">
      <div className="output-header">
        <div className="output-title">📄 Generated Content</div>
        {content && (
          <div className="output-actions">
            <button className="btn-ghost" onClick={handleCopy} style={{ padding: '8px 14px', fontSize: '13px' }}>
              {copied ? '✓ Copied!' : '📋 Copy'}
            </button>
            <button className="btn-ghost" onClick={handleDownload} style={{ padding: '8px 14px', fontSize: '13px' }}>
              ⬇ Download
            </button>
          </div>
        )}
      </div>

      {content ? (
        <div
          className="output-content"
          dangerouslySetInnerHTML={{ __html: markdownToHtml(content) }}
        />
      ) : (
        <div className="output-placeholder">
          <span className="output-placeholder-icon">📝</span>
          <div style={{ fontSize: 16, fontWeight: 600, marginBottom: 8 }}>Ready to create</div>
          <div style={{ fontSize: 14 }}>
            Select a tool, choose a model, enter your topic, and hit Generate.
          </div>
        </div>
      )}
    </div>
  )
}
