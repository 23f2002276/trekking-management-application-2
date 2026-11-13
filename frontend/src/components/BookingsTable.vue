<script setup>
import { cancelBooking, state } from '../store'
defineProps({ bookings: { type: Array, default: () => [] }, participants: Boolean })
const emit = defineEmits(['changed'])
async function cancel(booking) {
  if (window.confirm(`Cancel the booking for ${booking.trek_name}?`) && await cancelBooking(booking)) emit('changed')
}
</script>

<template>
  <div v-if="!bookings.length" class="text-muted-custom p-4 text-center">No bookings found.</div>
  <div v-else class="table-responsive">
    <table class="table">
      <thead><tr><th>Booking</th><th v-if="state.user.role !== 'user'">Trekker</th><th>Trek</th><th>Dates</th><th>Status</th><th>Actions</th></tr></thead>
      <tbody><tr v-for="booking in bookings" :key="booking.id">
        <td>#{{ booking.id }}</td>
        <td v-if="state.user.role !== 'user'"><strong>{{ booking.user_name }}</strong><div class="small">{{ booking.email }}</div><div v-if="participants" class="small">{{ booking.contact }}</div></td>
        <td>{{ booking.trek_name }}<div class="small text-muted-custom">{{ booking.location }}</div><span v-if="booking.archived" class="badge text-bg-secondary">Archived trek</span></td>
        <td>{{ booking.start_date }} to {{ booking.end_date }}<div class="small text-muted-custom">Booked {{ booking.created_at.slice(0, 10) }}</div></td>
        <td><span class="status" :class="'status-' + booking.status.toLowerCase()">{{ booking.status }}</span><div class="small mt-1">Trek {{ booking.trek_status.toLowerCase() }}</div></td>
        <td><button v-if="booking.status === 'Booked' && !['Started', 'Completed'].includes(booking.trek_status)" class="btn btn-sm btn-outline-danger" :disabled="state.busy" @click="cancel(booking)">Cancel booking</button><span v-else class="text-muted-custom">No actions</span></td>
      </tr></tbody>
    </table>
  </div>
</template>
