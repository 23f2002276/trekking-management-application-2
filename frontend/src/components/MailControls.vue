<script setup>
import { computed, ref } from 'vue'
import { sendMailing, state } from '../store'

const previous = new Date()
previous.setDate(1)
previous.setMonth(previous.getMonth() - 1)
const month = ref(`${previous.getFullYear()}-${String(previous.getMonth() + 1).padStart(2, '0')}`)
const current = new Date()
const maximumMonth = `${current.getFullYear()}-${String(current.getMonth() + 1).padStart(2, '0')}`
const dailyPending = computed(() => state.mailings.some(batch => batch.kind === 'daily' && ['Pending', 'Running'].includes(batch.status)))
const monthlyPending = computed(() => state.mailings.some(batch => batch.kind === 'monthly' && ['Pending', 'Running'].includes(batch.status)))
</script>

<template>
  <section class="panel p-3 p-md-4 mb-4">
    <div class="d-flex flex-wrap justify-content-between gap-2 mb-3"><h2 class="h5">Email reminders and reports</h2><a v-if="state.mailSettings.mailpit_url" :href="state.mailSettings.mailpit_url" class="btn btn-sm btn-outline-forest" target="_blank" rel="noopener noreferrer">Open Mailpit inbox</a></div>
    <div class="row g-4">
      <div class="col-md-6"><h3 class="h6">Daily reminders to trekkers</h3><p class="small text-muted-custom">Send start dates and instructions for booked treks starting within {{ state.mailSettings.reminder_days ?? 3 }} days. Runs daily at {{ state.mailSettings.daily_time || '08:00' }} {{ state.mailSettings.timezone || 'Asia/Kolkata' }}.</p><button class="btn btn-forest" :disabled="state.busy || dailyPending" @click="sendMailing('daily')">{{ dailyPending ? 'Sending daily reminders...' : 'Send daily reminders' }}</button></div>
      <div class="col-md-6"><h3 class="h6">Monthly activity report to Admin</h3><p class="small text-muted-custom">Includes treks conducted, users who participated, and popular treks. The previous month's report runs automatically on the first day of each month.</p><form class="d-flex flex-wrap gap-2 align-items-end" @submit.prevent="sendMailing('monthly', month)"><div><label for="mail-month" class="form-label small">Report month</label><input id="mail-month" v-model="month" class="form-control" type="month" :max="maximumMonth" required /></div><button class="btn btn-forest" :disabled="state.busy || monthlyPending">{{ monthlyPending ? 'Sending monthly report...' : 'Send monthly report to Admin' }}</button></form></div>
    </div>
    <h3 class="h6 mt-4">Recent email jobs</h3><p v-if="!state.mailings.length" class="small text-muted-custom mb-0">No email jobs yet.</p>
    <div v-else class="table-responsive"><table class="table"><thead><tr><th>Emails</th><th>Period</th><th>Trigger</th><th>Status</th><th>Messages captured</th></tr></thead><tbody><tr v-for="batch in state.mailings" :key="batch.id"><td>{{ batch.kind === 'daily' ? 'Trekker reminders' : 'Admin monthly report' }}</td><td>{{ batch.period }}</td><td>{{ batch.source }}</td><td><span :class="batch.status === 'Failed' ? 'text-danger' : batch.status === 'Completed' ? 'text-success' : 'text-muted-custom'">{{ batch.status }}</span><div v-if="batch.error" class="small text-danger">{{ batch.error }}</div><div v-if="batch.kind === 'daily' && batch.status === 'Completed' && !batch.sent_count" class="small text-muted-custom">No eligible upcoming bookings.</div></td><td>{{ batch.sent_count }}</td></tr></tbody></table></div>
  </section>
</template>
