<script setup>
import { computed } from 'vue'
import { exportHistory, state } from '../store'
import BookingsTable from './BookingsTable.vue'
const pending = computed(() => state.exports.some(item => item.status === 'Pending'))
</script>

<template>
  <div class="d-flex flex-wrap justify-content-between gap-3 mb-4"><div><h1 class="page-title">Trekking history</h1><p class="text-muted-custom">All your bookings, including upcoming, completed, and cancelled treks.</p></div><button class="btn btn-outline-forest align-self-start" :disabled="state.busy || pending" @click="exportHistory">{{ pending ? 'Preparing export...' : 'Export booking history CSV' }}</button></div>
  <section class="panel p-3 p-md-4 mb-4"><BookingsTable :bookings="state.bookings" /></section>
  <section class="panel p-4"><h2 class="h5">Your exports</h2><p class="small text-muted-custom">Exports include all your bookings and are prepared in the background.</p><p v-if="!state.exports.length" class="text-muted-custom">No exports requested.</p><ul v-else class="list-group list-group-flush"><li v-for="item in state.exports" :key="item.id" class="list-group-item d-flex flex-wrap justify-content-between gap-2 align-items-center"><div>{{ item.created_at.slice(0, 19).replace('T', ' ') }} UTC · {{ item.status }}<div v-if="item.error" class="small text-danger">{{ item.error }}</div></div><a v-if="item.status === 'Ready'" :href="`/api/exports/${item.id}/download`" class="btn btn-sm btn-outline-forest" download>Download CSV</a></li></ul></section>
</template>
