<script setup>
import { ref } from 'vue'
import AppSidebar from './AppSidebar.vue'
import { perform, refresh, state } from '../store'

defineProps({ role: String, page: String, userName: String })
const emit = defineEmits(['navigate', 'logout'])
const menuOpen = ref(false)
</script>

<template>
  <div class="app-shell">
    <AppSidebar :role="role" :page="page" :open="menuOpen" @close="menuOpen = false" @logout="emit('logout')" @navigate="value => { emit('navigate', value); menuOpen = false }" />
    <div class="page-area">
      <header class="topbar">
        <div class="d-flex align-items-center gap-3">
          <button class="btn mobile-menu" aria-label="Open menu" @click="menuOpen = true"><i class="bi bi-list fs-4"></i></button>
          <span class="fw-bold">Trekking Management</span>
        </div>
        <div class="d-flex align-items-center gap-2"><button class="btn btn-sm btn-outline-forest" :disabled="state.busy" aria-label="Refresh data" @click="perform(refresh, '', false)"><i class="bi bi-arrow-clockwise"></i></button><span class="d-none d-sm-inline small">{{ userName }}</span><span class="brand-mark" style="width:34px;height:34px"><i class="bi bi-person"></i></span></div>
      </header>
      <main class="page-content"><slot /></main>
    </div>
  </div>
</template>
