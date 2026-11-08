<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'
import { state } from '../store'
import StatCard from './StatCard.vue'
import MailControls from './MailControls.vue'
const month = ref(new Date().toISOString().slice(0, 7))
const report = ref(null)
const loading = ref(false)
async function load() {
  loading.value = true
  try {
    report.value = (await api(`/reports/monthly?month=${month.value}`)).report
  } catch (error) {
    state.error = error.message
    report.value = null
  } finally {
    loading.value = false
  }
}
onMounted(load)
</script>

<template>
  <h1 class="page-title">Monthly activity reports</h1><p class="text-muted-custom">The previous month's report is emailed automatically on the first day of each month.</p>
  <MailControls />
  <form class="d-flex flex-wrap align-items-end gap-3 mb-4" @submit.prevent="load"><div><label for="report-month" class="form-label">Report month</label><input id="report-month" v-model="month" class="form-control" type="month" required /></div><button class="btn btn-forest" :disabled="loading">Load report</button></form>
  <p v-if="loading" role="status">Loading report...</p><template v-else-if="report"><div class="row g-3 mb-4"><div class="col-md-6"><StatCard label="Treks completed this month" :value="report.treks_conducted" icon="bi-map" /></div><div class="col-md-6"><StatCard label="Distinct participants in completed treks" :value="report.users_participated" icon="bi-people" /></div></div>
    <section class="panel p-4"><h2 class="h5">Popular treks in {{ report.month }}</h2><p class="small text-muted-custom">Ranked by non-cancelled bookings made during this month.</p><p v-if="!report.popular_treks.length">No bookings for this period.</p><div v-else class="table-responsive"><table class="table"><thead><tr><th>Trek</th><th>Bookings</th></tr></thead><tbody><tr v-for="trek in report.popular_treks" :key="trek.id"><td>{{ trek.name }}</td><td>{{ trek.bookings }}</td></tr></tbody></table></div></section>
  </template>
</template>
