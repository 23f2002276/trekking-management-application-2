<script setup>
import { computed, ref } from 'vue'
import { state } from '../store'
import BookingsTable from './BookingsTable.vue'
const search = ref('')
const status = ref('')
const filtered = computed(() => state.bookings.filter(b => (!status.value || b.status === status.value) && `${b.trek_name} ${b.user_name} ${b.location} ${b.id}`.toLowerCase().includes(search.value.toLowerCase())))
</script>

<template>
  <h1 class="page-title mb-4">{{ state.user.role === 'admin' ? 'All bookings' : 'My bookings' }}</h1>
  <section class="panel p-3 p-md-4"><div class="row g-3 mb-3"><div class="col-md-8"><label for="booking-search" class="form-label">Search bookings</label><input id="booking-search" v-model="search" class="form-control" type="search" /></div><div class="col-md-4"><label for="booking-status" class="form-label">Status</label><select id="booking-status" v-model="status" class="form-select"><option value="">All statuses</option><option>Booked</option><option>Cancelled</option><option>Completed</option></select></div></div><BookingsTable :bookings="filtered" /></section>
</template>
