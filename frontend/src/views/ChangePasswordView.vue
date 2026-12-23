<script setup>
import { ref } from 'vue'
import { api } from '../api'
const oldPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const err = ref('')
const ok = ref('')
const busy = ref(false)
async function submit() {
  err.value = ''
  ok.value = ''
  if (newPassword.value !== confirmPassword.value) {
    err.value = 'New passwords do not match'
    return
  }
  busy.value = true
  try {
    await api.post('/auth/change-password', {
      old_password: oldPassword.value,
      new_password: newPassword.value
    })
    ok.value = 'Password updated successfully'
    oldPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''
  } catch (e) {
    err.value = e.message
  } finally {
    busy.value = false
  }
}
</script>
<template>
  <div class="card narrow">
    <h2>Change Password</h2>
    <form @submit.prevent="submit">
      <label>Current Password</label>
      <input v-model="oldPassword" type="password" required />
      <label>New Password</label>
      <input v-model="newPassword" type="password" minlength="8" required />
      <label>Confirm New Password</label>
      <input v-model="confirmPassword" type="password" minlength="8" required />
      <button class="primary" :disabled="busy">{{ busy ? 'Updating...' : 'Update Password' }}</button>
    </form>
    <p v-if="err" class="error">{{ err }}</p>
    <p v-if="ok" class="success">{{ ok }}</p>
  </div>
</template>
