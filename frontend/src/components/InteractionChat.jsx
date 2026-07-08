import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { sendChatMessage, addUserChatMessage } from '../store/interactionsSlice'

export default function InteractionChat() {
  const dispatch = useDispatch()
  const chatHistory = useSelector((state) => state.interactions.chatHistory)
  const [input, setInput] = useState('')
  const [repName, setRepName] = useState('')
  const [sending, setSending] = useState(false)

  const handleSend = async (e) => {
    e.preventDefault()
    if (!input.trim() || sending) return

    const message = input
    setInput('')
    dispatch(addUserChatMessage(message))
    setSending(true)
    await dispatch(sendChatMessage({ message, repName: repName || 'Unknown Rep' }))
    setSending(false)
  }

  return (
    <div className="interaction-chat">
      <div className="form-row">
        <label>Your name</label>
        <input value={repName} onChange={(e) => setRepName(e.target.value)} placeholder="Rep name" />
      </div>

      <div className="chat-window">
        {chatHistory.length === 0 && (
          <p className="chat-placeholder">
            Try: "Met Dr. Sharma today, discussed side effects of Drug X, she wants more
            clinical data, follow up in 2 weeks"
          </p>
        )}
        {chatHistory.map((msg, idx) => (
          <div key={idx} className={`chat-bubble ${msg.role}`}>
            <span>{msg.text}</span>
            {msg.toolUsed && <div className="tool-tag">tool: {msg.toolUsed}</div>}
          </div>
        ))}
        {sending && <div className="chat-bubble agent">Thinking…</div>}
      </div>

      <form className="chat-input-row" onSubmit={handleSend}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Describe what happened during your visit…"
          disabled={sending}
        />
        <button type="submit" className="primary-btn" disabled={sending}>
          Send
        </button>
      </form>
    </div>
  )
}