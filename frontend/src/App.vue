<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { api } from './api'
import { bootstrap, clearSession, perform, poll, state } from './store'
import LoginPage from './components/LoginPage.vue'
import RegisterPage from './components/RegisterPage.vue'
import AppLayout from './components/AppLayout.vue'
import AdminDashboard from './components/AdminDashboard.vue'
import ManageTreks from './components/ManageTreks.vue'
import ManagePeople from './components/ManagePeople.vue'
import StaffDashboard from './components/StaffDashboard.vue'
import StaffManageTrek from './components/StaffManageTrek.vue'
import UserDashboard from './components/UserDashboard.vue'
import BrowseTreks from './components/BrowseTreks.vue'
import TrekHistory from './components/TrekHistory.vue'
import BookingsView from './components/BookingsView.vue'
import ProfilePage from './components/ProfilePage.vue'
import ReportsPage from './components/ReportsPage.vue'
import NotificationsPage from './components/NotificationsPage.vue'
import ExportNotifications from './components/ExportNotifications.vue'

const page = ref('login')
const selectedTrek = ref(null)
const home = computed(() => `${state.user?.role || 'user'}-dashboard`)
const permitted = computed(() => ({
  admin: ['admin-dashboard', 'manage-treks', 'manage-staff', 'manage-users', 'bookings', 'reports'],
  staff: ['staff-dashboard', 'staff-trek'],
  user: ['user-dashboard', 'browse-treks', 'bookings', 'trek-history']
}[state.user?.role] || []).concat(['profile', 'notifications']))
let timer

watch(() => state.user?.id, () => { page.value = state.user ? home.value : 'login'; selectedTrek.value = null })

function navigate(next) {
  if (permitted.value.includes(next)) page.value = next
}

function manage(trek) {
  selectedTrek.value = trek.id
  page.value = 'staff-trek'
}

async function logout() {
  await perform(async () => {
    await api('/auth/logout', { method: 'POST' })
    clearSession()
  }, '', false)
}

onMounted(async () => {
  await bootstrap()
  timer = window.setInterval(poll, 5000)
})
onUnmounted(() => window.clearInterval(timer))
</script>

<template>
  <div v-if="state.loading" class="p-5 text-center" role="status">Loading Trekly...</div>
  <template v-else-if="!state.user">
    <RegisterPage v-if="page === 'register'" @back="page = 'login'" @registered="page = 'login'" />
    <LoginPage v-else @register="page = 'register'" />
  </template>
  <AppLayout v-else :role="state.user.role" :page="page" :user-name="state.user.name" @navigate="navigate" @logout="logout">
    <ExportNotifications @history="navigate('trek-history')" />
    <div v-if="state.error" class="alert alert-danger" role="alert">{{ state.error }}<button class="btn-close float-end" aria-label="Dismiss error" @click="state.error = ''"></button></div>
    <div v-if="state.message" class="alert alert-success" role="status">{{ state.message }}<button class="btn-close float-end" aria-label="Dismiss message" @click="state.message = ''"></button></div>
    <AdminDashboard v-if="page === 'admin-dashboard'" @navigate="navigate" />
    <ManageTreks v-else-if="page === 'manage-treks'" />
    <ManagePeople v-else-if="page === 'manage-staff'" key="staff" type="staff" />
    <ManagePeople v-else-if="page === 'manage-users'" key="users" type="users" />
    <StaffDashboard v-else-if="page === 'staff-dashboard' || (page === 'staff-trek' && !selectedTrek)" @manage="manage" />
    <StaffManageTrek v-else-if="page === 'staff-trek'" :trek-id="selectedTrek" @back="selectedTrek = null; page = 'staff-dashboard'" />
    <UserDashboard v-else-if="page === 'user-dashboard'" @navigate="navigate" />
    <BrowseTreks v-else-if="page === 'browse-treks'" />
    <TrekHistory v-else-if="page === 'trek-history'" />
    <BookingsView v-else-if="page === 'bookings'" />
    <ProfilePage v-else-if="page === 'profile'" />
    <ReportsPage v-else-if="page === 'reports'" />
    <NotificationsPage v-else-if="page === 'notifications'" />
  </AppLayout>
</template>
