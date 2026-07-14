const TOOLS = [
  {
    id: 'article',
    name: 'Article',
    icon: '📰',
    desc: 'Long-form content',
  },
  {
    id: 'blog',
    name: 'Blog Post',
    icon: '✍️',
    desc: 'Engaging blog writing',
  },
  {
    id: 'rewrite',
    name: 'Rewrite',
    icon: '🔄',
    desc: 'Improve existing text',
  },
  {
    id: 'paragraph',
    name: 'Paragraph',
    icon: '📝',
    desc: 'Short, focused content',
  },
]

export default function ToolSelector({ selected, onChange }) {
  return (
    <div>
      <div className="tool-grid">
        {TOOLS.map((tool) => (
          <div
            key={tool.id}
            className={`tool-card ${selected === tool.id ? 'selected' : ''}`}
            onClick={() => onChange(tool.id)}
            role="button"
            aria-pressed={selected === tool.id}
          >
            <span className="tool-card-icon">{tool.icon}</span>
            <div className="tool-card-name">{tool.name}</div>
            <div className="tool-card-desc">{tool.desc}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
