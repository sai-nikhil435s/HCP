import { useSelector } from 'react-redux'

/**
 * READ-ONLY form panel — replicates the "Log HCP Interaction" layout.
 *
 * Per the assignment's split-screen requirement: manual typing into this
 * form is NOT allowed. It only ever displays whatever the AI agent (right
 * panel) has extracted and saved via the log_interaction / edit_interaction
 * tools. All inputs are disabled by design.
 */
export default function InteractionForm() {
  const draft = useSelector((state) => state.interactions.draftInteraction)

  const isEmpty = !draft.hcp_name && !draft.topics_discussed && !draft.notes

  const dateValue = draft.interaction_date ? draft.interaction_date.slice(0, 10) : ''
  const timeValue = draft.interaction_date ? draft.interaction_date.slice(11, 16) : ''

  return (
    <div className="interaction-form">
      <h2 className="form-title">Log HCP Interaction</h2>
      <p className="form-hint">
        This panel is read-only — fields are populated automatically by the AI
        assistant on the right as you describe your visit.
      </p>

      {isEmpty && <p className="chat-placeholder">No interaction logged yet in this session.</p>}

      <h4 className="section-label">Interaction Details</h4>

      <div className="form-grid-2">
        <div className="form-row">
          <label>HCP Name</label>
          <input value={draft.hcp_name || ''} disabled readOnly />
        </div>
        <div className="form-row">
          <label>Interaction Type</label>
          <input value={draft.interaction_type || ''} disabled readOnly />
        </div>
      </div>

      <div className="form-grid-2">
        <div className="form-row">
          <label>Date</label>
          <input value={dateValue} disabled readOnly />
        </div>
        <div className="form-row">
          <label>Time</label>
          <input value={timeValue} disabled readOnly />
        </div>
      </div>

      <div className="form-row">
        <label>Attendees</label>
        <input value={draft.attendees || ''} disabled readOnly placeholder="Enter names or search..." />
      </div>

      <div className="form-row">
        <label>Topics Discussed</label>
        <textarea value={draft.topics_discussed || ''} disabled readOnly rows={3} />
      </div>

      <h4 className="section-label">Materials Shared / Samples Distributed</h4>

      <div className="form-row">
        <label>Materials Shared</label>
        <div className="readonly-chip-row">
          <span className="readonly-chip">{draft.materials_shared || 'None'}</span>
        </div>
      </div>

      <div className="form-row">
        <label>Samples Distributed</label>
        <div className="readonly-chip-row">
          <span className="readonly-chip">{draft.samples_distributed || 'No samples added.'}</span>
        </div>
      </div>

      <h4 className="section-label">Observed/Inferred HCP Sentiment</h4>
      <div className="sentiment-radio-row">
        {['positive', 'neutral', 'negative'].map((s) => (
          <label key={s} className={`sentiment-radio ${draft.sentiment === s ? 'active' : ''}`}>
            <input type="radio" checked={draft.sentiment === s} disabled readOnly />
            {s === 'positive' && '🙂 Positive'}
            {s === 'neutral' && '😐 Neutral'}
            {s === 'negative' && '🙁 Negative'}
          </label>
        ))}
      </div>

      <div className="form-row">
        <label>Outcomes</label>
        <textarea value={draft.outcomes || ''} disabled readOnly rows={2} placeholder="Key outcomes or agreements..." />
      </div>

      <div className="form-row">
        <label>Follow-up Actions</label>
        <textarea value={draft.follow_up_actions || ''} disabled readOnly rows={2} />
      </div>
    </div>
  )
}
