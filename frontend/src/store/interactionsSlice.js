import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../api/client'

// Async thunks — talk to the FastAPI backend

export const fetchInteractions = createAsyncThunk(
  'interactions/fetchAll',
  async () => {
    const res = await api.get('/interactions/')
    return res.data
  }
)

export const sendChatMessage = createAsyncThunk(
  'interactions/sendChatMessage',
  async ({ message, repName }) => {
    const res = await api.post('/chat/', { message, rep_name: repName })
    return res.data
  }
)

const emptyDraft = {
  id: null,
  hcp_name: '',
  rep_name: '',
  interaction_date: '',
  interaction_type: '',
  attendees: '',
  topics_discussed: '',
  materials_shared: '',
  samples_distributed: '',
  sentiment: '',
  outcomes: '',
  follow_up_actions: '',
  notes: '',
}

const interactionsSlice = createSlice({
  name: 'interactions',
  initialState: {
    items: [],
    chatHistory: [], // { role: 'user' | 'agent', text: string, toolUsed?: string }
    // The LEFT-PANEL form is a read-only reflection of whatever the agent has
    // logged/edited so far. It is NEVER edited by direct user typing —
    // only sendChatMessage (via the agent + its tools) can change it.
    draftInteraction: emptyDraft,
    status: 'idle',
    error: null,
  },
  reducers: {
    addUserChatMessage: (state, action) => {
      state.chatHistory.push({ role: 'user', text: action.payload })
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.status = 'loading'
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.items = action.payload
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.chatHistory.push({
          role: 'agent',
          text: action.payload.reply,
          toolUsed: action.payload.tool_used,
        })
        // If the agent's tool touched an interaction, reflect it in the
        // read-only left-hand form immediately.
        if (action.payload.interaction) {
          state.draftInteraction = { ...state.draftInteraction, ...action.payload.interaction }
        }
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        // Surface the failure in the chat instead of silently hanging on
        // "Thinking..." forever. Groq rate-limit errors, network errors,
        // etc. all land here.
        const detail =
          action.error?.message || 'Something went wrong talking to the AI assistant.'
        state.chatHistory.push({
          role: 'agent',
          text: `⚠️ ${detail}`,
        })
      })
  },
})

export const { addUserChatMessage } = interactionsSlice.actions
export default interactionsSlice.reducer