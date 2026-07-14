export default function GenerateButton({ onClick, loading, disabled }) {
  return (
    <div className="generate-btn-wrap">
      <button
        className="btn-gradient generate-btn"
        onClick={onClick}
        disabled={disabled || loading}
      >
        {loading ? (
          <>
            <span className="spinner" />
            Generating…
          </>
        ) : (
          <>
            <span>✦</span>
            Generate Content
          </>
        )}
      </button>
    </div>
  )
}
