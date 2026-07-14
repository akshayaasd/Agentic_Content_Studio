export default function ImageOutput({ imageBase64 }) {
  if (!imageBase64) return null

  const src = imageBase64.startsWith('data:')
    ? imageBase64
    : `data:image/png;base64,${imageBase64}`

  const handleDownload = () => {
    const a = document.createElement('a')
    a.href = src
    a.download = 'ai-generated-image.png'
    a.click()
  }

  return (
    <div className="image-container glass-card">
      <div className="output-header" style={{ marginBottom: 16 }}>
        <div className="output-title">🖼️ AI Generated Image</div>
      </div>
      <div className="image-wrapper">
        <img src={src} alt="AI Generated" style={{ borderRadius: 12 }} />
        <div className="image-overlay">
          <button className="btn-gradient" onClick={handleDownload} style={{ padding: '8px 18px', fontSize: '13px' }}>
            ⬇ Download
          </button>
        </div>
      </div>
    </div>
  )
}
