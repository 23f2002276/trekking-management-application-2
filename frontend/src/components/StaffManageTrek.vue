<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import { perform, state } from '../store'
import BookingsTable from './BookingsTable.vue'
const props = defineProps({ trekId: Number })
defineEmits(['back'])
const trek = computed(() => state.treks.find(t => t.id === props.trekId))
const participants = ref([])
const slots = ref(trek.value?.slots || 0)
const status = ref(trek.value?.status || 'Open')
const loading = ref(true)
const locked = computed(() => !trek.value || ['Pending', 'Approved', 'Completed'].includes(trek.value.status))
async function load() {
  try {
    participants.value = (await api(`/treks/${props.trekId}/participants`)).bookings
  } catch (error) {
    state.error = error.message
  } finally {
    loading.value = false
  }
}
async function save() {
  if (!trek.value) return
  if (status.value === 'Completed' && !window.confirm('Complete this trek and update every active participant’s history?')) return
  if (await perform(() => api(`/treks/${props.trekId}`, { method: 'PATCH', body: { total_slots: trek.value.participants + Number(slots.value), status: status.value } }), 'Trek updated.')) {
    slots.value = trek.value.slots
    await load()
  }
}
onMounted(load)
</script>

<template>
  <button class="btn btn-link link-success p-0 mb-3" @click="$emit('back')">Back to assigned treks</button>
  <template v-if="trek"><h1 class="page-title mb-4">Manage {{ trek.name }}</h1><div class="row g-4">
    <div class="col-lg-4"><section class="panel p-4"><h2 class="h5">Trek details</h2><p>{{ trek.location }} · {{ trek.difficulty }} · {{ trek.duration }} days</p><p>{{ trek.start_date }} to {{ trek.end_date }}</p><p class="instructions">{{ trek.instructions }}</p><p>{{ trek.participants }} participants · {{ trek.total_slots }} total places</p>
      <form @submit.prevent="save"><fieldset :disabled="locked || state.busy"><div class="mb-3"><label for="staff-slots" class="form-label">Available places</label><input id="staff-slots" v-model.number="slots" class="form-control" type="number" min="0" :max="10000 - trek.participants" required /></div><div class="mb-3"><label for="staff-status" class="form-label">Trek status</label><select id="staff-status" v-model="status" class="form-select"><option v-if="['Pending', 'Approved'].includes(status)">{{ status }}</option><option v-if="trek.status !== 'Started'">Open</option><option v-if="trek.status !== 'Started'">Closed</option><option>Started</option><option>Completed</option></select></div><button class="btn btn-forest w-100">Update trek</button></fieldset></form>
      <p v-if="locked" class="small text-muted-custom mt-3">{{ trek.status === 'Completed' ? 'Completed treks are retained as history.' : 'An administrator must open this trek before staff can update it.' }}</p>
    </section></div>
    <div class="col-lg-8"><section class="panel p-3 p-md-4"><h2 class="h5 mb-3">Participants</h2><p v-if="loading" role="status">Loading participants...</p><BookingsTable v-else :bookings="participants" participants @changed="load" /></section></div>
  </div></template>
  <p v-else class="alert alert-warning">This trek is no longer assigned to you.</p>
</template>
