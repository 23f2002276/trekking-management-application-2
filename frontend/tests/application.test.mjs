import assert from 'node:assert/strict'
import { after, test } from 'node:test'
import { createServer } from 'vite'
import { createSSRApp } from 'vue'
import { renderToString } from '@vue/server-renderer'

const server = await createServer({ server: { middlewareMode: true, hmr: false }, appType: 'custom' })
const { api } = await server.ssrLoadModule('/src/api.js')
const { state, bootstrap, clearSession, perform, bookTrek, cancelBooking, poll, sendMailing, exportHistory, dismissExportNotice } = await server.ssrLoadModule('/src/store.js')
const originalFetch = globalThis.fetch
const trek = { id: 1, name: 'Mountain Trail', location: 'Himachal', difficulty: 'Moderate', duration: 4, total_slots: 2, participants: 0, slots: 2, staff_id: 2, staff_name: 'Staff', status: 'Open', start_date: '2099-01-01', end_date: '2099-01-04', instructions: 'Meet at 7 AM.', archived: 0 }
const user = { id: 3, name: 'Trekker', email: 'trekker@example.com', contact: '9876543210', role: 'user', status: 'Active' }
let exports = []
let immediateExport = false
let mailings = []
let bookings = []
let requests = []
let unauthorized = false

function installAPI() {
  clearSession()
  exports = []
  immediateExport = false
  requests = []
  unauthorized = false
  bookings = []
  mailings = []
  globalThis.fetch = async (url, options = {}) => {
    requests.push({ url, ...options })
    const body = options.body ? JSON.parse(options.body) : {}
    const method = options.method || 'GET'
    if (unauthorized && url !== '/api/auth/session') return Response.json({ error: 'Please sign in.' }, { status: 401 })
    if (url === '/api/auth/session') return Response.json({ user, csrf: 'session-token' })
    if (url === '/api/bookings' && method === 'POST') {
      assert.equal(options.headers['X-CSRF-Token'], 'session-token')
      assert.equal(body.trek_id, trek.id)
      bookings.push({ id: 1, user_id: user.id, trek_id: trek.id, trek_name: trek.name, user_name: user.name, email: user.email, location: trek.location, start_date: trek.start_date, end_date: trek.end_date, created_at: '2098-12-01T00:00:00Z', status: 'Booked', trek_status: 'Open' })
      return Response.json({ booking: bookings[0] }, { status: 201 })
    }
    if (url === '/api/bookings/1/cancel') {
      bookings[0].status = 'Cancelled'
      return Response.json({ message: 'Cancelled.' })
    }
    if (url === '/api/bookings') return Response.json({ bookings })
    if (url === '/api/treks') {
      const participants = bookings.filter(b => b.status !== 'Cancelled').length
      return Response.json({ treks: [{ ...trek, participants, slots: 2 - participants }] })
    }
    if (url === '/api/mailings' && method === 'POST') {
      assert.equal(options.headers['X-CSRF-Token'], 'session-token')
      const batch = { id: String(mailings.length + 1), kind: body.kind, period: body.month || '2099-01-01', source: 'Manual', status: 'Pending', sent_count: 0 }
      mailings.push(batch)
      return Response.json({ batch }, { status: 202 })
    }
    if (url === '/api/mailings') return Response.json({ batches: mailings, mailpit_url: 'http://localhost:8025', reminder_days: 3, daily_time: '08:00', timezone: 'Asia/Kolkata' })
    if (url === '/api/dashboard') return Response.json({ counts: { treks: 1, users: 1, staff: 1, bookings: bookings.length, participants: 0, ongoing: 0 } })
    if (url === '/api/notifications') return Response.json({ notifications: [] })
    if (url === '/api/exports' && method === 'POST') {
      const item = { id: `export-${exports.length + 1}`, status: immediateExport ? 'Ready' : 'Pending', created_at: '2099-01-01T00:00:00Z' }
      exports.push(item)
      return Response.json({ id: item.id, status: 'Pending' }, { status: 202 })
    }
    if (url === '/api/exports') return Response.json({ exports })
    if (url.startsWith('/api/people')) return Response.json({ people: [] })
    return Response.json({ error: 'Not found.' }, { status: 404 })
  }
}

after(async () => {
  globalThis.fetch = originalFetch
  await server.close()
})

test('booking and cancellation refresh availability and booking history together', async () => {
  installAPI()
  await bootstrap()
  assert.equal(state.user.id, user.id)
  assert.equal(await bookTrek(trek), true)
  assert.equal(state.treks[0].slots, 1)
  assert.equal(state.bookings[0].status, 'Booked')
  assert.equal(await cancelBooking(state.bookings[0]), true)
  assert.equal(state.treks[0].slots, 2)
  assert.equal(state.bookings[0].status, 'Cancelled')
})

test('newly confirmed bookings appear in history and remain after cancellation', async () => {
  installAPI()
  await bootstrap()
  await bookTrek(trek)
  const component = (await server.ssrLoadModule('/src/components/TrekHistory.vue')).default
  const booked = await renderToString(createSSRApp(component))
  assert.match(booked, /Mountain Trail/)
  assert.match(booked, /status-booked/)
  assert.doesNotMatch(booked, /No bookings found/)
  await cancelBooking(state.bookings[0])
  const cancelled = await renderToString(createSSRApp(component))
  assert.match(cancelled, /Mountain Trail/)
  assert.match(cancelled, /status-cancelled/)
})

test('unauthorized mutations clear private data and present the error', async () => {
  installAPI()
  await bootstrap()
  unauthorized = true
  assert.equal(await bookTrek(trek), false)
  assert.equal(state.user, null)
  assert.deepEqual([...state.bookings], [])
  assert.deepEqual([...state.treks], [])
  assert.equal(state.error, 'Please sign in.')
  assert.equal(state.busy, false)
})

test('session revocation during background polling signs the user out', async () => {
  installAPI()
  await bootstrap()
  unauthorized = true
  await poll()
  assert.equal(state.user, null)
  assert.match(state.error, /session ended/)
})

test('API reports failures without overwriting successful state', async () => {
  installAPI()
  await bootstrap()
  assert.equal(await perform(() => api('/missing'), '', false), false)
  assert.equal(state.user.id, user.id)
  assert.equal(state.error, 'Not found.')
})

test('role screens render real API data without Vue warnings', async () => {
  installAPI()
  await bootstrap()
  await bookTrek(trek)
  state.staff = [{ id: 2, name: 'Staff', email: 'staff@example.com', contact: '9876543210', status: 'Active' }]
  state.users = [user]
  const pages = {
    admin: ['AdminDashboard', 'ManageTreks', 'ManagePeople', 'BookingsView', 'ReportsPage', 'ProfilePage', 'NotificationsPage'],
    staff: ['StaffDashboard', 'StaffManageTrek'],
    user: ['UserDashboard', 'BrowseTreks', 'TrekHistory']
  }
  for (const [role, components] of Object.entries(pages)) {
    state.user = { ...user, role }
    for (const name of components) {
      const component = (await server.ssrLoadModule(`/src/components/${name}.vue`)).default
      const app = createSSRApp(component, name === 'StaffManageTrek' ? { trekId: trek.id } : {})
      const warnings = []
      app.config.warnHandler = message => warnings.push(message)
      const html = await renderToString(app)
      assert.ok(html.length > 50, name)
      assert.deepEqual(warnings, [], name)
      assert.doesNotMatch(html, /undefined|NaN/, name)
    }
  }
})

test('admin mail controls queue monthly and daily jobs and show delivery progress', async () => {
  installAPI()
  await bootstrap()
  state.user = { ...user, role: 'admin' }
  assert.equal(await sendMailing('monthly', '2098-12'), true)
  assert.equal(state.mailings[0].status, 'Pending')
  const component = (await server.ssrLoadModule('/src/components/MailControls.vue')).default
  const queued = await renderToString(createSSRApp(component))
  assert.match(queued, /Monthly activity report to Admin/)
  assert.match(queued, /Daily reminders to trekkers/)
  assert.match(queued, /Sending monthly report/)
  assert.match(queued, /http:\/\/localhost:8025/)
  mailings[0].status = 'Completed'
  mailings[0].sent_count = 1
  await poll()
  assert.equal(state.mailings[0].status, 'Completed')
  assert.equal(state.mailings[0].sent_count, 1)
  assert.equal(await sendMailing('daily'), true)
  const dailyRequest = requests.filter(request => request.url === '/api/mailings' && request.method === 'POST').at(-1)
  assert.deepEqual(JSON.parse(dailyRequest.body), { kind: 'daily' })
})

test('mail delivery failures remain visible to the administrator', async () => {
  installAPI()
  await bootstrap()
  state.user = { ...user, role: 'admin' }
  const fetchAPI = globalThis.fetch
  globalThis.fetch = (url, options) => url === '/api/mailings' && options?.method === 'POST'
    ? Promise.resolve(Response.json({ error: 'Mailpit is unavailable.' }, { status: 503 }))
    : fetchAPI(url, options)
  assert.equal(await sendMailing('daily'), false)
  assert.equal(state.error, 'Mailpit is unavailable.')
  assert.equal(state.user.role, 'admin')
})

test('clearing a session removes all role-specific data', () => {
  clearSession()
  for (const field of ['treks', 'bookings', 'staff', 'users', 'notifications', 'exports', 'exportNotices', 'mailings']) assert.equal(state[field].length, 0)
  assert.equal(state.user, null)
})


test('finished exports show a persistent completion notification with a download link', async () => {
  installAPI()
  await bootstrap()
  assert.equal(await exportHistory(), true)
  assert.equal(state.exports[0].status, 'Pending')
  assert.equal(state.exportNotices.length, 0)
  exports[0].status = 'Ready'
  await poll()
  assert.equal(state.exportNotices.length, 1)
  assert.equal(state.exportNotices[0].downloadUrl, '/api/exports/export-1/download')
  assert.doesNotMatch(state.message, /Export queued/)
  const component = (await server.ssrLoadModule('/src/components/ExportNotifications.vue')).default
  const html = await renderToString(createSSRApp(component))
  assert.match(html, /CSV export ready/)
  assert.match(html, /Your booking history CSV is ready to download/)
  assert.match(html, /href="\/api\/exports\/export-1\/download"/)
  assert.match(html, /role="status"/)
  await poll()
  assert.equal(state.exportNotices.length, 1)
  dismissExportNotice('export-1')
  await poll()
  assert.equal(state.exportNotices.length, 0)
})

test('exports completed before the first refresh still announce completion', async () => {
  installAPI()
  await bootstrap()
  immediateExport = true
  await exportHistory()
  assert.equal(state.exports[0].status, 'Ready')
  assert.equal(state.exportNotices.length, 1)
  assert.equal(state.exportNotices[0].status, 'Ready')
  assert.equal(state.message, '')
})

test('failed background exports announce the failure and remove the queued banner', async () => {
  installAPI()
  await bootstrap()
  await exportHistory()
  Object.assign(exports[0], { status: 'Failed', error: 'The export timed out. Please retry.' })
  await poll()
  assert.equal(state.exportNotices[0].status, 'Failed')
  assert.match(state.exportNotices[0].message, /timed out/)
  assert.equal(state.exportNotices[0].downloadUrl, null)
  assert.equal(state.message, '')
  const component = (await server.ssrLoadModule('/src/components/ExportNotifications.vue')).default
  const html = await renderToString(createSSRApp(component))
  assert.match(html, /role="alert"/)
  assert.match(html, /CSV export failed/)
  assert.doesNotMatch(html, /Download CSV/)
})

test('existing finished exports do not produce stale alerts on sign in', async () => {
  installAPI()
  exports.push({ id: 'old-export', status: 'Ready', created_at: '2098-01-01T00:00:00Z' })
  await bootstrap()
  await poll()
  assert.equal(state.exportNotices.length, 0)
})

test('pending exports restored on sign in notify when they finish', async () => {
  installAPI()
  exports.push({ id: 'restored-export', status: 'Pending', created_at: '2099-01-01T00:00:00Z' })
  await bootstrap()
  exports[0].status = 'Ready'
  await poll()
  assert.equal(state.exportNotices[0].id, 'restored-export')
  clearSession()
  assert.equal(state.exportNotices.length, 0)
  await bootstrap()
  await poll()
  assert.equal(state.exportNotices.length, 0)
})
