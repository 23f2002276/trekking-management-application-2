<script setup>
import { reactive } from 'vue'
import { api } from '../api'
import { perform, state } from '../store'
const form = reactive({ name: state.user.name, email: state.user.email, contact: state.user.contact, current_password: '', password: '', confirm: '' })
async function save() {
  if (form.password !== form.confirm) return
  if (await perform(async () => { state.user = (await api('/profile', { method: 'PATCH', body: form })).user }, 'Profile updated.')) Object.assign(form, { current_password: '', password: '', confirm: '' })
}
</script>

<template>
  <h1 class="page-title mb-4">My profile</h1><form class="panel p-4 profile-form" @submit.prevent="save"><p class="text-muted-custom">Signed in as {{ state.user.role === 'user' ? 'trekker' : state.user.role }}.</p>
    <div class="mb-3"><label for="profile-name" class="form-label">Full name</label><input id="profile-name" v-model="form.name" class="form-control" maxlength="100" autocomplete="name" required /></div>
    <div class="mb-3"><label for="profile-email" class="form-label">Email</label><input id="profile-email" v-model="form.email" class="form-control" type="email" maxlength="254" autocomplete="email" required /></div>
    <div class="mb-3"><label for="profile-contact" class="form-label">Contact</label><input id="profile-contact" v-model="form.contact" class="form-control" type="tel" maxlength="25" autocomplete="tel" required /></div>
    <div class="mb-3"><label for="profile-current" class="form-label">Current password, required to change email or password</label><input id="profile-current" v-model="form.current_password" class="form-control" type="password" autocomplete="current-password" maxlength="128" :required="Boolean(form.password) || form.email !== state.user.email" /></div>
    <div class="mb-3"><label for="profile-password" class="form-label">New password, optional</label><input id="profile-password" v-model="form.password" class="form-control" type="password" autocomplete="new-password" minlength="8" maxlength="128" /></div>
    <div class="mb-3"><label for="profile-confirm" class="form-label">Confirm new password</label><input id="profile-confirm" v-model="form.confirm" class="form-control" type="password" autocomplete="new-password" minlength="8" maxlength="128" :required="Boolean(form.password)" /></div>
    <p v-if="form.confirm && form.password !== form.confirm" class="text-danger">Passwords do not match.</p><button class="btn btn-forest" :disabled="state.busy || form.password !== form.confirm">Save profile</button>
  </form>
</template>
