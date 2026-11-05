<script setup>
import { reactive } from 'vue'
import { api } from '../api'
import { perform, state } from '../store'

const emit = defineEmits(['back', 'registered'])
const form = reactive({ name: '', email: '', contact: '', password: '', confirm: '' })
async function register() {
  if (form.password !== form.confirm) return
  if (await perform(() => api('/auth/register', { method: 'POST', body: form }), 'Account created. You can now sign in.', false)) emit('registered')
}
</script>

<template>
  <div class="auth-page">
    <section class="auth-visual"><div class="brand"><img class="brand-emblem" src="/trekly-emblem.png" alt="" width="52" height="52" />Trekly</div><h1>Find your trail.</h1><div class="auth-quote">Browse treks, reserve a place, and keep your trekking history together.</div></section>
    <section class="auth-form-wrap">
      <form class="auth-card" @submit.prevent="register">
        <button type="button" class="btn btn-link link-success p-0 mb-3" @click="state.error = ''; $emit('back')">Back to sign in</button>
        <h2 class="fw-bold mb-4">Create your trekker account</h2>
        <div v-if="state.error" class="alert alert-danger" role="alert">{{ state.error }}</div>
        <div class="mb-3"><label for="register-name" class="form-label">Full name</label><input id="register-name" v-model="form.name" class="form-control" autocomplete="name" maxlength="100" required /></div>
        <div class="mb-3"><label for="register-email" class="form-label">Email address</label><input id="register-email" v-model="form.email" class="form-control" type="email" autocomplete="email" maxlength="254" required /></div>
        <div class="mb-3"><label for="register-contact" class="form-label">Contact number</label><input id="register-contact" v-model="form.contact" class="form-control" type="tel" autocomplete="tel" maxlength="25" required /></div>
        <div class="mb-3"><label for="register-password" class="form-label">Password</label><input id="register-password" v-model="form.password" class="form-control" type="password" autocomplete="new-password" minlength="8" maxlength="128" required /></div>
        <div class="mb-3"><label for="register-confirm" class="form-label">Confirm password</label><input id="register-confirm" v-model="form.confirm" class="form-control" type="password" autocomplete="new-password" minlength="8" maxlength="128" required /></div>
        <p v-if="form.confirm && form.password !== form.confirm" class="text-danger">Passwords do not match.</p>
        <div class="form-check my-4"><input id="terms" class="form-check-input" type="checkbox" required /><label class="form-check-label" for="terms">I agree to the booking and safety terms.</label></div>
        <button class="btn btn-forest btn-lg w-100" :disabled="state.busy || form.password !== form.confirm">{{ state.busy ? 'Creating account...' : 'Create account' }}</button>
      </form>
    </section>
  </div>
</template>
