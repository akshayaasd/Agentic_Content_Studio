const STAGES = [
  { id: 'researching', label: 'Researching', icon: '🔍', desc: 'Gathering information and sources' },
  { id: 'writing',     label: 'Writing',     icon: '✍️', desc: 'Crafting your content' },
  { id: 'editing',     label: 'Editing',     icon: '✨', desc: 'Polishing and refining' },
  { id: 'image',       label: 'Generating Image', icon: '🖼️', desc: 'Creating AI illustration' },
  { id: 'done',        label: 'Done',        icon: '✅', desc: 'Content ready!' },
]

function getStageIndex(stageId) {
  return STAGES.findIndex(s => s.id === stageId)
}

export default function ProgressStream({ currentStage, stageMessages, research }) {
  if (!currentStage) return null

  const currentIdx = getStageIndex(currentStage)

  return (
    <div className="progress-container glass-card">
      <div className="progress-title">
        <div className="progress-pulse" />
        Agent Progress
      </div>

      <div className="stages-list">
        {STAGES.map((stage, idx) => {
          const isDone = idx < currentIdx || currentStage === 'done'
          const isActive = stage.id === currentStage && currentStage !== 'done'
          const isPending = idx > currentIdx

          return (
            <div
              key={stage.id}
              className={`stage-item ${isActive ? 'active' : ''} ${isDone ? 'done' : ''}`}
              style={{ opacity: isPending ? 0.4 : 1 }}
            >
              <div className="stage-icon">
                {stage.icon}
              </div>
              <div className="stage-content">
                <div className="stage-name">{stage.label}</div>
                <div className="stage-message">
                  {stageMessages[stage.id] || stage.desc}
                </div>
              </div>
              <div>
                {isActive && <div className="stage-spinner" />}
                {isDone && <div className="stage-checkmark">✓</div>}
              </div>
            </div>
          )
        })}
      </div>

      {research && (
        <div className="research-box">
          <div className="research-box-title">🔍 Research Summary</div>
          <div style={{ whiteSpace: 'pre-wrap' }}>{research}</div>
        </div>
      )}
    </div>
  )
}
