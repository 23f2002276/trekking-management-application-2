<script setup>
import { computed } from 'vue'
import trekImage from '../assets/trekking-hero.png'
import { bookTrek, state } from '../store'
const props = defineProps({ trek: Object })
const booked = computed(() => state.bookings.some(b => b.trek_id === props.trek.id && b.status !== 'Cancelled'))
const available = computed(() => props.trek.status === 'Open' && props.trek.slots > 0 && !booked.value)
const label = computed(() => booked.value ? 'Already booked' : props.trek.status !== 'Open' ? 'Bookings not open' : props.trek.slots <= 0 ? 'Fully booked' : 'Book trek')
</script>

<template>
  <article class="panel trek-card"><div class="position-relative"><img class="trek-image" :src="trekImage" :alt="trek.name" /><span class="difficulty">{{ trek.difficulty }}</span></div><div class="p-3 p-lg-4">
    <div class="small text-success fw-semibold mb-1">{{ trek.location }}</div><h3 class="h5 fw-bold">{{ trek.name }}</h3>
    <p class="small text-muted-custom">{{ trek.start_date }} to {{ trek.end_date }} · {{ trek.duration }} days</p>
    <p v-if="trek.staff_name" class="small">Led by {{ trek.staff_name }}</p><p v-if="trek.instructions" class="small instructions">{{ trek.instructions }}</p>
    <div class="d-flex justify-content-between small mb-2"><span>{{ trek.status }}</span><strong>{{ trek.slots }} places left</strong></div>
    <div class="progress mb-3" role="progressbar" :aria-valuenow="trek.participants" :aria-valuemax="trek.total_slots" aria-valuemin="0" aria-label="Reserved places"><div class="progress-bar" :style="{ width: `${trek.participants / trek.total_slots * 100}%` }"></div></div>
    <button class="btn w-100" :class="available ? 'btn-forest' : 'btn-light border'" :disabled="!available || state.busy" @click="bookTrek(trek)">{{ label }}</button>
  </div></article>
</template>
