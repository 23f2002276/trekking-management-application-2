<script setup>
import { api } from '../api'
import { perform, state } from '../store'
function markRead() {
  return perform(() => api('/notifications/read', { method: 'PATCH' }), 'Notifications marked as read.')
}
</script>

<template>
  <div class="d-flex flex-wrap justify-content-between gap-3 mb-4"><h1 class="page-title">Notifications</h1><button class="btn btn-outline-forest" :disabled="state.busy || !state.notifications.some(n => !n.is_read)" @click="markRead">Mark all as read</button></div>
  <section class="panel p-4"><p v-if="!state.notifications.length" class="text-muted-custom">No notifications yet.</p><ul v-else class="list-group list-group-flush"><li v-for="notification in state.notifications" :key="notification.id" class="list-group-item py-3"><p :class="{ 'fw-bold': !notification.is_read }">{{ notification.message }}</p><span class="small text-muted-custom">{{ notification.created_at.replace('T', ' ').replace('Z', ' UTC') }}</span></li></ul></section>
</template>
