<script setup>
import { computed } from 'vue'
import { exportHistory, state } from '../store'
import TrekCard from './TrekCard.vue'
import BookingsTable from './BookingsTable.vue'
defineEmits(['navigate'])
const openTreks = computed(() => state.treks.filter(t => t.status === 'Open').slice(0, 3))
const upcoming = computed(() => state.bookings.filter(b => b.status === 'Booked'))
const pending = computed(() => state.exports.some(item => item.status === 'Pending'))
</script>

<template>
  <section class="panel hero-card mb-4"><div class="hero-copy"><h2>Welcome, {{ state.user.name }}</h2><p>Discover your next mountain experience.</p><button class="btn btn-light" @click="$emit('navigate', 'browse-treks')">Explore all treks</button></div></section>
  <h1 class="page-title mb-3">Open treks</h1><div class="row g-4 mb-4"><div v-for="trek in openTreks" :key="trek.id" class="col-md-6 col-xl-4"><TrekCard :trek="trek" /></div></div><p v-if="!openTreks.length" class="text-muted-custom">No open treks yet.</p>
  <section class="panel p-3 p-md-4"><h2 class="h5 mb-3">Your upcoming bookings</h2><BookingsTable :bookings="upcoming" /></section>
  <section class="panel p-4 mt-4"><h2 class="h5">Booking history</h2><p class="text-muted-custom">Download a CSV of all your bookings. Completed exports appear in History.</p><div class="d-flex flex-wrap gap-2"><button class="btn btn-outline-forest" :disabled="state.busy || pending" @click="exportHistory">{{ pending ? 'Preparing export...' : 'Export booking history CSV' }}</button><button class="btn btn-outline-forest" @click="$emit('navigate', 'trek-history')">View history and downloads</button></div></section>
</template>
