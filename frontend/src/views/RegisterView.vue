<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { auth, loadMe } from '../auth'
const router = useRouter()
const name = ref('')
const email = ref('')
const phone = ref('')
const password = ref('')
const err = ref('')
const busy = ref(false)
async function submit() {
  err.value = ''
  busy.value = true
  try {
    await api.post('/auth/register', {
      name: name.value,
      email: email.value,
      phone: phone.value,
      password: password.value
    })
    await loadMe()
    router.push(auth.user ? '/requests' : '/login')
  } catch (e) {
    err.value = e.message
  } finally {
    busy.value = false
  }
}
</script>
<template>
  <div class="card narrow">
    <h2>Register</h2>
    <form @submit.prevent="submit">
      <label>Name</label>
      <input v-model="name" type="text" required />
      <label>Email</label>
      <input v-model="email" type="email" required />
      <label>Phone</label>
      <input v-model="phone" type="text" required />
      <label>Password</label>
      <input v-model="password" type="password" minlength="8" required />
      <button class="primary" :disabled="busy">{{ busy ? 'Creating account...' : 'Register' }}</button>
    </form>
    <p v-if="err" class="error">{{ err }}</p>
    <p class="muted">Already have an account? <router-link to="/login">Login</router-link></p>
  </div>
</template>
