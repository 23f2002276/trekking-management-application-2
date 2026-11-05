<script setup>
import { computed } from 'vue'
import { state } from '../store'

const props = defineProps({ role: String, page: String, open: Boolean })
const emit = defineEmits(['navigate', 'logout', 'close'])

const menus = {
  admin: [
    ['admin-dashboard', 'bi-grid', 'Dashboard'], ['manage-treks', 'bi-map', 'Treks'],
    ['manage-staff', 'bi-person-badge', 'Trekking staff'], ['manage-users', 'bi-people', 'Trekkers'],
    ['bookings', 'bi-calendar-check', 'All bookings'], ['reports', 'bi-bar-chart', 'Reports']
  ],
  staff: [
    ['staff-dashboard', 'bi-grid', 'Dashboard'], ['staff-trek', 'bi-map', 'My treks']
  ],
  user: [
    ['user-dashboard', 'bi-grid', 'Dashboard'], ['browse-treks', 'bi-binoculars', 'Browse treks'],
    ['bookings', 'bi-bookmark', 'My bookings'], ['trek-history', 'bi-clock-history', 'History']
  ]
}

const roleLabel = computed(() => props.role === 'user' ? 'Trekker' : props.role)
</script>

<template>
  <aside class="sidebar" :class="{ open }">
    <div class="d-flex justify-content-between align-items-center">
      <div class="brand"><img class="brand-emblem" src="/trekly-emblem.png" alt="" width="52" height="52" />Trekly</div>
      <button class="btn btn-sm text-white sidebar-close" aria-label="Close menu" @click="emit('close')"><i class="bi bi-x-lg"></i></button>
    </div>
    <p class="sidebar-role">{{ roleLabel }} workspace</p>
    <nav>
      <button v-for="item in menus[role]" :key="item[2]" class="nav-link-custom" :class="{ active: page === item[0] }" @click="emit('navigate', item[0])">
        <i class="bi" :class="item[1]"></i><span>{{ item[2] }}</span>
      </button>
    </nav>
    <div class="sidebar-footer">
      <button class="nav-link-custom" :class="{ active: page === 'notifications' }" @click="emit('navigate', 'notifications')"><i class="bi bi-bell"></i>Notifications <span class="badge bg-warning text-dark">{{ state.notifications.filter(n => !n.is_read).length }}</span></button>
      <button class="nav-link-custom" :class="{ active: page === 'profile' }" @click="emit('navigate', 'profile')"><i class="bi bi-person"></i>Profile</button>
      <button class="nav-link-custom" :disabled="state.busy" @click="emit('logout')"><i class="bi bi-box-arrow-left"></i>Log out</button>
    </div>
  </aside>
</template>
