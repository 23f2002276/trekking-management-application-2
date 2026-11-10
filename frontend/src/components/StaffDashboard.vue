<script setup>
import { state } from '../store'
import StatCard from './StatCard.vue'
defineEmits(['manage'])
</script>

<template>
  <h1 class="page-title">Welcome, {{ state.user.name }}</h1><p class="text-muted-custom mb-4">Your assigned treks and participants.</p>
  <div class="row g-3 mb-4"><div class="col-md-4"><StatCard label="Assigned treks" :value="state.counts.treks" icon="bi-map" /></div><div class="col-md-4"><StatCard label="Registered participants" :value="state.counts.participants" icon="bi-people" /></div><div class="col-md-4"><StatCard label="Ongoing treks" :value="state.counts.ongoing" icon="bi-compass" /></div></div>
  <section class="panel p-3 p-md-4"><h2 class="h5 mb-3">My assigned treks</h2><p v-if="!state.treks.length" class="text-muted-custom">No treks assigned yet.</p><div v-else class="table-responsive"><table class="table"><thead><tr><th>Trek</th><th>Dates</th><th>Participants</th><th>Status</th><th>Actions</th></tr></thead><tbody><tr v-for="trek in state.treks" :key="trek.id"><td><strong>{{ trek.name }}</strong><div class="small">{{ trek.location }}</div></td><td>{{ trek.start_date }} to {{ trek.end_date }}</td><td>{{ trek.participants }} / {{ trek.total_slots }}</td><td><span class="status" :class="'status-' + trek.status.toLowerCase()">{{ trek.status }}</span></td><td><button class="btn btn-sm btn-outline-forest" @click="$emit('manage', trek)">Manage and view participants</button></td></tr></tbody></table></div></section>
</template>
