import { reactive } from 'vue'
import { api } from './api'

export const state = reactive({
  user: null, treks: [], bookings: [], staff: [], users: [], counts: {},
  notifications: [], exports: [], exportNotices: [], mailings: [], mailSettings: {}, error: '', message: '', busy: false, loading: true
})

const trackedExports = new Set()
const announcedExports = new Set()
const exportQueuedMessage = 'Export queued. You will be notified here when the CSV is ready.'

export function clearSession() {
  trackedExports.clear()
  announcedExports.clear()
  Object.assign(state, { user: null, treks: [], bookings: [], staff: [], users: [], counts: {}, notifications: [], exports: [], exportNotices: [], mailings: [], mailSettings: {} })
}

function updateExports(exports) {
  state.exports = exports
  for (const item of exports) {
    if (item.status === 'Pending') trackedExports.add(item.id)
    if (!trackedExports.has(item.id) || announcedExports.has(item.id) || !['Ready', 'Failed'].includes(item.status)) continue
    announcedExports.add(item.id)
    trackedExports.delete(item.id)
    state.exportNotices.push({
      id: item.id,
      status: item.status,
      message: item.status === 'Ready' ? 'Your booking history CSV is ready to download.' : item.error || 'Your booking history export failed. Please try again.',
      downloadUrl: item.status === 'Ready' ? `/api/exports/${item.id}/download` : null
    })
    if (state.message === exportQueuedMessage) state.message = ''
  }
}

export function dismissExportNotice(id) {
  state.exportNotices = state.exportNotices.filter(notice => notice.id !== id)
}

function updateMailings(data) {
  state.mailings = data.batches
  state.mailSettings = data
}

export async function refresh() {
  if (!state.user) return
  const userId = state.user.id
  const role = state.user.role
  const requests = [api('/treks'), api('/dashboard'), api('/notifications')]
  if (role !== 'staff') requests.push(api('/bookings'))
  if (role === 'admin') requests.push(api('/people?role=staff'), api('/people?role=user'), api('/mailings'))
  if (role === 'user') requests.push(api('/exports'))
  const results = await Promise.all(requests)
  if (state.user?.id !== userId) return
  state.treks = results[0].treks
  state.counts = results[1].counts
  state.notifications = results[2].notifications
  if (role !== 'staff') state.bookings = results[3].bookings
  if (role === 'admin') {
    state.staff = results[4].people
    state.users = results[5].people
    updateMailings(results[6])
  }
  if (role === 'user') updateExports(results[4].exports)
}

export async function perform(operation, message = '', reload = true) {
  if (state.busy) return false
  state.busy = true
  state.error = ''
  state.message = ''
  try {
    await operation()
    state.message = message
    if (reload) await refresh()
    return true
  } catch (error) {
    if (error.status === 401) clearSession()
    state.error = error.message
    return false
  } finally {
    state.busy = false
  }
}

export async function bootstrap() {
  try {
    const data = await api('/auth/session')
    state.user = data.user
    await refresh()
  } catch (error) {
    if (error.status === 401) clearSession()
    state.error = error.message
  } finally {
    state.loading = false
  }
}

export async function poll() {
  if (!state.user || state.busy) return
  try {
    const userId = state.user.id
    const role = state.user.role
    const resource = role === 'user' ? '/exports' : role === 'admin' ? '/mailings' : null
    const results = await Promise.all([api('/notifications'), ...(resource ? [api(resource)] : [])])
    if (state.user?.id !== userId) return
    state.notifications = results[0].notifications
    if (results[1] && role === 'user') updateExports(results[1].exports)
    if (results[1] && role === 'admin') updateMailings(results[1])
  } catch (error) {
    if (error.status === 401) {
      clearSession()
      state.error = 'Your session ended. Please sign in again.'
    }
  }
}

export function bookTrek(trek) {
  return perform(() => api('/bookings', { method: 'POST', body: { trek_id: trek.id } }), `Your place on ${trek.name} is booked.`)
}

export function cancelBooking(booking) {
  return perform(() => api(`/bookings/${booking.id}/cancel`, { method: 'PATCH' }), 'Booking cancelled.')
}

export function exportHistory() {
  return perform(async () => {
    const result = await api('/exports', { method: 'POST' })
    trackedExports.add(result.id)
  }, exportQueuedMessage)
}

export function sendMailing(kind, month) {
  return perform(() => api('/mailings', { method: 'POST', body: { kind, ...(kind === 'monthly' ? { month } : {}) } }), 'Email job queued. Delivery status will update below.')
}
