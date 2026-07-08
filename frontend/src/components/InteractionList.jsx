import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchInteractions } from '../store/interactionsSlice'

export default function InteractionList() {
  const dispatch = useDispatch()
  const { items, status } = useSelector((state) => state.interactions)

  useEffect(() => {
    dispatch(fetchInteractions())
  }, [dispatch])

  return (
    <div className="interaction-list">
      <h2>Recent Interactions</h2>
      {status === 'loading' && <p>Loading…</p>}
      {status === 'succeeded' && items.length === 0 && <p>No interactions logged yet.</p>}
      <ul>
        {items.map((item) => (
          <li key={item.id} className="interaction-card">
            <div className="card-header">
              <strong>{item.hcp_name}</strong>
              <span className={`sentiment-badge ${item.sentiment}`}>{item.sentiment}</span>
            </div>
            <div className="card-body">
              <span>{item.topics_discussed}</span>
              <span className="card-date">
                {item.interaction_date ? new Date(item.interaction_date).toLocaleDateString() : ''}
              </span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
