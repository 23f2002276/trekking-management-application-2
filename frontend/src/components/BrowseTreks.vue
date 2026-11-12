<script setup>
import { computed, ref } from 'vue'
import { state } from '../store'
import TrekCard from './TrekCard.vue'
const search = ref('')
const difficulty = ref('')
const location = ref('')
const duration = ref('')
const locations = computed(() => [...new Set(state.treks.map(t => t.location))].sort())
const filtered = computed(() => state.treks.filter(t => `${t.name} ${t.location}`.toLowerCase().includes(search.value.toLowerCase()) && (!difficulty.value || t.difficulty === difficulty.value) && (!location.value || t.location === location.value) && (!duration.value || t.duration <= Number(duration.value))))
</script>

<template>
  <div class="mb-4"><h1 class="page-title">Find your next trek</h1><p class="text-muted-custom">Explore approved and open routes. Only open treks accept bookings.</p></div>
  <section class="panel p-3 mb-4"><div class="row g-3">
    <div class="col-lg-4"><label for="browse-search" class="form-label">Search</label><input id="browse-search" v-model="search" class="form-control" type="search" placeholder="Trek or destination" /></div>
    <div class="col-sm-4 col-lg-3"><label for="browse-difficulty" class="form-label">Difficulty</label><select id="browse-difficulty" v-model="difficulty" class="form-select"><option value="">All difficulties</option><option>Easy</option><option>Moderate</option><option>Hard</option></select></div>
    <div class="col-sm-4 col-lg-3"><label for="browse-location" class="form-label">Location</label><select id="browse-location" v-model="location" class="form-select"><option value="">All locations</option><option v-for="place in locations" :key="place">{{ place }}</option></select></div>
    <div class="col-sm-4 col-lg-2"><label for="browse-duration" class="form-label">Maximum days</label><input id="browse-duration" v-model="duration" class="form-control" type="number" min="1" max="365" /></div>
  </div></section>
  <p class="small text-muted-custom">{{ filtered.length }} treks found</p><div class="row g-4"><div v-for="trek in filtered" :key="trek.id" class="col-md-6 col-xl-4"><TrekCard :trek="trek" /></div></div>
  <div v-if="!filtered.length" class="panel p-5 text-center">No matching treks. Try changing the filters or check again later.</div>
</template>
