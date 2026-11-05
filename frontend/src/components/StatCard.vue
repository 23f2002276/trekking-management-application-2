<script setup>
defineProps({ label: String, value: [String, Number], icon: String, note: String })
</script>

<template>
  <div class="panel stat-card">
    <div class="d-flex justify-content-between align-items-start">
      <div><div class="text-muted-custom small mb-2">{{ label }}</div><div class="stat-number">{{ value }}</div></div>
      <div class="stat-icon"><i class="bi" :class="icon"></i></div>
    </div>
    <div v-if="note" class="small text-muted-custom mt-3">{{ note }}</div>
  </div>
</template>
