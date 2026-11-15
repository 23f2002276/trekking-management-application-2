<script setup>
import { dismissExportNotice, state } from '../store'

defineEmits(['history'])
</script>

<template>
  <div class="toast-container position-fixed bottom-0 end-0 p-3 export-notices" aria-live="polite" aria-relevant="additions">
    <div v-for="notice in state.exportNotices" :key="notice.id" class="toast show" :class="notice.status === 'Ready' ? 'border-success' : 'border-danger'" :role="notice.status === 'Ready' ? 'status' : 'alert'" aria-atomic="true">
      <div class="toast-header"><i class="bi me-2" :class="notice.status === 'Ready' ? 'bi-check-circle-fill text-success' : 'bi-exclamation-circle-fill text-danger'" aria-hidden="true"></i><strong class="me-auto">{{ notice.status === 'Ready' ? 'CSV export ready' : 'CSV export failed' }}</strong><button type="button" class="btn-close" aria-label="Dismiss export notification" @click="dismissExportNotice(notice.id)"></button></div>
      <div class="toast-body"><p class="mb-3">{{ notice.message }}</p><div class="d-flex flex-wrap gap-2"><a v-if="notice.downloadUrl" :href="notice.downloadUrl" class="btn btn-forest btn-sm" download>Download CSV</a><button type="button" class="btn btn-outline-forest btn-sm" @click="$emit('history')">View export history</button></div></div>
    </div>
  </div>
</template>
