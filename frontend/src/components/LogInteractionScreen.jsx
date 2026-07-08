import InteractionForm from './InteractionForm'
import InteractionChat from './InteractionChat'

/**
 * Split-screen Log Interaction Screen.
 *
 * LEFT panel  = read-only interaction form, populated only by the AI agent.
 * RIGHT panel = chat interface where the rep talks to the AI agent, which
 *               calls LangGraph tools (log_interaction, edit_interaction, etc)
 *               to actually create/update the record shown on the left.
 */
export default function LogInteractionScreen() {
  return (
    <div className="log-screen">
      <div className="split-screen">
        <div className="split-panel left-panel">
          <InteractionForm />
        </div>
        <div className="split-panel right-panel">
          <h3 className="ai-panel-title">🤖 AI Assistant</h3>
          <p className="ai-panel-subtitle">Log Interaction details here via chat</p>
          <InteractionChat />
        </div>
      </div>
    </div>
  )
}
