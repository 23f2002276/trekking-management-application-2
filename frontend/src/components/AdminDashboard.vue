<script setup>
import { state } from '../store'
import StatCard from './StatCard.vue'
import BookingsTable from './BookingsTable.vue'
import MailControls from './MailControls.vue'
defineEmits(['navigate'])
</script>

<template>
  <div class="d-flex flex-wrap justify-content-between gap-3 mb-4"><div><h1 class="page-title">Welcome, {{ state.user.name }}</h1><p class="text-muted-custom">Trekking activity across the platform.</p></div><button class="btn btn-forest align-self-start" @click="$emit('navigate', 'manage-treks')">Manage treks</button></div>
  <div class="row g-3 mb-4">
    <div class="col-6 col-xl-3"><StatCard label="Current treks" :value="state.counts.treks" icon="bi-map" /></div>
    <div class="col-6 col-xl-3"><StatCard label="Registered trekkers" :value="state.counts.users" icon="bi-people" /></div>
    <div class="col-6 col-xl-3"><StatCard label="Trekking staff" :value="state.counts.staff" icon="bi-person-badge" /></div>
    <div class="col-6 col-xl-3"><StatCard label="All bookings" :value="state.counts.bookings" icon="bi-calendar-check" /></div>
  </div>
  <MailControls />
  <section class="panel p-3 p-md-4 mb-4"><div class="d-flex justify-content-between mb-3"><h2 class="h5">Recent bookings</h2><button class="btn btn-sm btn-outline-forest" @click="$emit('navigate', 'bookings')">View all</button></div><BookingsTable :bookings="state.bookings.slice(0, 5)" /></section>
  <section class="panel p-4"><h2 class="h5">Quick actions</h2><div class="d-flex flex-wrap gap-2 mt-3"><button class="btn btn-outline-forest" @click="$emit('navigate', 'manage-staff')">Manage staff</button><button class="btn btn-outline-forest" @click="$emit('navigate', 'manage-users')">Manage trekkers</button><button class="btn btn-outline-forest" @click="$emit('navigate', 'reports')">Activity reports</button></div></section>
</template>
