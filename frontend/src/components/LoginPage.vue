<script setup>
import { ref } from 'vue'
import { api } from '../api'
import { perform, state } from '../store'

defineEmits(['register'])
const email = ref('')
const password = ref('')

function login() {
  return perform(async () => {
    const data = await api('/auth/login', { method: 'POST', body: { email: email.value, password: password.value } })
    state.user = data.user
  })
}
</script>

<template>
  <div class="auth-page">
    <section class="auth-visual">
      <div class="brand"><img class="brand-emblem" src="/trekly-emblem.png" alt="" width="52" height="52" />Trekly</div>
      <h1>Every summit starts with a single step.</h1>
    </section>
    <section class="auth-form-wrap">
      <form class="auth-card" @submit.prevent="login">
        <h2 class="fw-bold mb-2">Sign in to Trekly</h2>
        <p class="text-muted-custom mb-4">Sign in with your admin, staff, or trekker account.</p>
        <div v-if="state.error" class="alert alert-danger" role="alert">{{ state.error }}</div>
        <div v-if="state.message" class="alert alert-success" role="status">{{ state.message }}</div>
        <div class="mb-3"><label for="login-email" class="form-label">Email address</label><input id="login-email" v-model="email" class="form-control form-control-lg" type="email" autocomplete="username" required maxlength="254" /></div>
        <div class="mb-4"><label for="login-password" class="form-label">Password</label><input id="login-password" v-model="password" class="form-control form-control-lg" type="password" autocomplete="current-password" required maxlength="128" /></div>
        <button class="btn btn-forest btn-lg w-100" :disabled="state.busy">{{ state.busy ? 'Signing in...' : 'Sign in' }}</button>
        <p class="text-center mt-4">New trekker? <button type="button" class="btn btn-link link-success p-0" @click="state.error = ''; state.message = ''; $emit('register')">Create an account</button></p>
        <p class="small text-muted-custom">Staff accounts are created by the administrator.</p>
      </form>
    </section>
  </div>
</template>
