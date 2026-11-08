<script setup>
import { computed, reactive, ref } from 'vue'
import { api } from '../api'
import { perform, state } from '../store'

const search = ref('')
const showForm = ref(false)
const editing = ref(null)
const includeArchived = ref(false)
const defaults = () => ({ name: '', location: '', difficulty: 'Easy', total_slots: 10, staff_id: '', status: 'Pending', start_date: '', end_date: '', instructions: '' })
const form = reactive(defaults())
const filtered = computed(() => state.treks.filter(t => (includeArchived.value || !t.archived) && `${t.name} ${t.location} ${t.staff_name || ''}`.toLowerCase().includes(search.value.toLowerCase())))
const activeStaff = computed(() => state.staff.filter(person => person.status === 'Active'))

function open(trek = null) {
  editing.value = trek?.id || null
  Object.assign(form, defaults(), trek || {}, { staff_id: trek?.staff_id || '' })
  showForm.value = true
}
async function save() {
  const path = editing.value ? `/treks/${editing.value}` : '/treks'
  if (await perform(() => api(path, { method: editing.value ? 'PATCH' : 'POST', body: form }), 'Trek saved.')) showForm.value = false
}
function archive(trek) {
  if (window.confirm(`Remove ${trek.name}? Active bookings will be cancelled and history will be preserved.`)) perform(() => api(`/treks/${trek.id}`, { method: 'DELETE' }), 'Trek archived.')
}
</script>

<template>
  <div class="d-flex flex-wrap justify-content-between gap-3 mb-4"><div><h1 class="page-title">Manage treks</h1><p class="text-muted-custom">Create routes, assign staff, and control availability.</p></div><button class="btn btn-forest align-self-start" :disabled="state.busy" @click="open()">Add new trek</button></div>
  <form v-if="showForm" class="panel p-4 mb-4" @submit.prevent="save">
    <h2 class="h5 mb-3">{{ editing ? 'Edit trek' : 'New trek' }}</h2>
    <div class="row g-3">
      <div class="col-md-6"><label for="trek-name" class="form-label">Trek name</label><input id="trek-name" v-model="form.name" class="form-control" maxlength="150" required /></div>
      <div class="col-md-6"><label for="trek-location" class="form-label">Location</label><input id="trek-location" v-model="form.location" class="form-control" maxlength="150" required /></div>
      <div class="col-md-4"><label for="trek-difficulty" class="form-label">Difficulty</label><select id="trek-difficulty" v-model="form.difficulty" class="form-select"><option>Easy</option><option>Moderate</option><option>Hard</option></select></div>
      <div class="col-md-4"><label for="trek-capacity" class="form-label">Total capacity</label><input id="trek-capacity" v-model.number="form.total_slots" class="form-control" type="number" min="1" max="10000" required /></div>
      <div class="col-md-4"><label for="trek-status" class="form-label">Status</label><select id="trek-status" v-model="form.status" class="form-select"><option>Pending</option><option>Approved</option><option>Open</option><option>Closed</option><option v-if="editing">Started</option><option v-if="editing">Completed</option></select></div>
      <div class="col-md-4"><label for="trek-start" class="form-label">Start date</label><input id="trek-start" v-model="form.start_date" class="form-control" type="date" required /></div>
      <div class="col-md-4"><label for="trek-end" class="form-label">End date</label><input id="trek-end" v-model="form.end_date" class="form-control" type="date" :min="form.start_date" required /></div>
      <div class="col-md-4"><label for="trek-staff" class="form-label">Assigned staff</label><select id="trek-staff" v-model="form.staff_id" class="form-select"><option value="">Unassigned</option><option v-for="person in activeStaff" :key="person.id" :value="person.id">{{ person.name }}</option></select></div>
      <div class="col-12"><label for="trek-instructions" class="form-label">Meeting point and instructions</label><textarea id="trek-instructions" v-model="form.instructions" class="form-control" maxlength="4000" rows="3"></textarea></div>
    </div>
    <p class="small text-muted-custom mt-3">Duration is calculated from the dates. Opening a trek requires active assigned staff. Completion updates participant history.</p>
    <div class="text-end"><button type="button" class="btn btn-light me-2" :disabled="state.busy" @click="showForm = false">Cancel</button><button class="btn btn-forest" :disabled="state.busy">Save trek</button></div>
  </form>
  <section class="panel p-3 p-md-4">
    <label for="trek-search" class="form-label">Search treks, locations, or staff</label><input id="trek-search" v-model="search" class="form-control mb-3" type="search" />
    <div class="form-check mb-3"><input id="archived" v-model="includeArchived" type="checkbox" class="form-check-input" /><label for="archived" class="form-check-label">Include archived treks</label></div>
    <p v-if="!filtered.length" class="text-muted-custom">No matching treks. Create your first route above.</p>
    <div v-else class="table-responsive"><table class="table"><thead><tr><th>Trek</th><th>Dates</th><th>Staff</th><th>Availability</th><th>Status</th><th>Actions</th></tr></thead><tbody><tr v-for="trek in filtered" :key="trek.id">
      <td><strong>{{ trek.name }}</strong><div class="small">{{ trek.location }} · {{ trek.difficulty }} · {{ trek.duration }} days</div></td>
      <td>{{ trek.start_date }} to {{ trek.end_date }}</td><td>{{ trek.staff_name || 'Unassigned' }}</td><td>{{ trek.slots }} / {{ trek.total_slots }} places left</td>
      <td><span class="status" :class="'status-' + trek.status.toLowerCase()">{{ trek.status }}</span><div v-if="trek.archived" class="small">Archived</div></td>
      <td><div v-if="!trek.archived" class="d-flex gap-2"><button v-if="trek.status !== 'Completed'" class="btn btn-sm btn-outline-forest" :disabled="state.busy" @click="open(trek)">Edit</button><button class="btn btn-sm btn-outline-danger" :disabled="state.busy" @click="archive(trek)">Remove</button></div></td>
    </tr></tbody></table></div>
  </section>
</template>
