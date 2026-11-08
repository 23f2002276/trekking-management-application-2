<script setup>
import { computed, reactive, ref } from 'vue'
import { api } from '../api'
import { perform, state } from '../store'

const props = defineProps({ type: { type: String, default: 'users' } })
const search = ref('')
const showForm = ref(false)
const editing = ref(null)
const form = reactive({ name: '', email: '', contact: '', password: '' })
const title = computed(() => props.type === 'staff' ? 'Trekking staff' : 'Trekkers')
const people = computed(() => props.type === 'staff' ? state.staff : state.users)
const filtered = computed(() => people.value.filter(person => `${person.name} ${person.email} ${person.contact}`.toLowerCase().includes(search.value.toLowerCase())))

function open(person = null) {
  editing.value = person?.id || null
  Object.assign(form, { name: '', email: '', contact: '', password: '' }, person || {}, { password: '' })
  showForm.value = true
}
async function save() {
  if (await perform(() => api(editing.value ? `/people/${editing.value}` : '/people', { method: editing.value ? 'PATCH' : 'POST', body: form }), 'Account saved.')) showForm.value = false
}
function setStatus(person, status) {
  return perform(() => api(`/people/${person.id}`, { method: 'PATCH', body: { status } }), 'Account status updated.')
}
</script>

<template>
  <div class="d-flex flex-wrap justify-content-between gap-3 mb-4"><div><h1 class="page-title">Manage {{ title.toLowerCase() }}</h1><p class="text-muted-custom">Update accounts and control access.</p></div><button v-if="type === 'staff'" class="btn btn-forest align-self-start" :disabled="state.busy" @click="open()">Create staff</button></div>
  <form v-if="showForm" class="panel p-4 mb-4" @submit.prevent="save"><h2 class="h5">{{ editing ? 'Edit account' : 'Create staff account' }}</h2><div class="row g-3 mt-1">
    <div class="col-md-6"><label for="person-name" class="form-label">Full name</label><input id="person-name" v-model="form.name" class="form-control" maxlength="100" required /></div>
    <div class="col-md-6"><label for="person-email" class="form-label">Email</label><input id="person-email" v-model="form.email" class="form-control" type="email" maxlength="254" required /></div>
    <div class="col-md-6"><label for="person-contact" class="form-label">Contact</label><input id="person-contact" v-model="form.contact" class="form-control" type="tel" maxlength="25" required /></div>
    <div class="col-md-6"><label for="person-password" class="form-label">{{ editing ? 'New password, optional' : 'Initial password' }}</label><input id="person-password" v-model="form.password" class="form-control" type="password" autocomplete="new-password" minlength="8" maxlength="128" :required="!editing" /></div>
  </div><p v-if="!editing" class="small text-muted-custom mt-3">Share the initial credentials with the staff member. They can change their password in their profile.</p><div class="text-end mt-3"><button type="button" class="btn btn-light me-2" :disabled="state.busy" @click="showForm = false">Cancel</button><button class="btn btn-forest" :disabled="state.busy">Save account</button></div></form>
  <section class="panel p-3 p-md-4"><label for="people-search" class="form-label">Search {{ title.toLowerCase() }}</label><input id="people-search" v-model="search" class="form-control mb-3" type="search" />
    <p v-if="!filtered.length" class="text-muted-custom">No matching accounts.</p>
    <div v-else class="table-responsive"><table class="table"><thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Contact</th><th>Status</th><th>Actions</th></tr></thead><tbody><tr v-for="person in filtered" :key="person.id"><td>#{{ person.id }}</td><td>{{ person.name }}</td><td>{{ person.email }}</td><td>{{ person.contact }}</td><td><span class="status" :class="'status-' + person.status.toLowerCase()">{{ person.status }}</span></td><td><div class="d-flex flex-wrap gap-2"><button class="btn btn-sm btn-outline-forest" :disabled="state.busy" @click="open(person)">Edit</button><button v-if="person.status !== 'Active'" class="btn btn-sm btn-outline-success" :disabled="state.busy" @click="setStatus(person, 'Active')">Activate</button><button v-if="person.status === 'Active'" class="btn btn-sm btn-outline-secondary" :disabled="state.busy" @click="setStatus(person, 'Inactive')">Deactivate</button><button v-if="person.status !== 'Blacklisted'" class="btn btn-sm btn-outline-danger" :disabled="state.busy" @click="setStatus(person, 'Blacklisted')">Blacklist</button></div></td></tr></tbody></table></div>
    <p class="small text-muted-custom mt-3 mb-0">Inactive and blacklisted accounts cannot sign in. Existing sessions are revoked when an account is updated.</p>
  </section>
</template>
