<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { loadMe } from '../auth'
const router = useRouter()
const email = ref('')
const password = ref('')
const err = ref('')
const busy = ref(false)
async function submit() {
  err.value = ''
  busy.value = true
  try {
    await api.post('/auth/login', { email: email.value, password: password.value })
    await loadMe()
    router.push('/requests')
  } catch (e) {
    err.value = e.message
  } finally {
    busy.value = false
  }
}
</script>
<template>
  <div class="card narrow">
    <h2>Login</h2>
    <form @submit.prevent="submit">
      <label>Email</label>
      <input v-model="email" type="email" required />
      <label>Password</label>
      <input v-model="password" type="password" required />
      <button class="primary" :disabled="busy">{{ busy ? 'Logging in...' : 'Login' }}</button>
    </form>
    <p v-if="err" class="error">{{ err }}</p>
    <p class="muted">No account? <router-link to="/register">Register</router-link></p>
  </div>
</template>
