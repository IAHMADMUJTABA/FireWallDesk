<script setup>
import { useRouter } from 'vue-router'
import { auth, logout } from './auth'
const router = useRouter()
async function doLogout() {
  await logout()
  router.push('/login')
}
</script>
<template>
  <nav>
    <span class="brand">FirewallDesk</span>
    <template v-if="auth.user">
      <router-link to="/requests">My requests</router-link>
      <router-link to="/requests/new">New request</router-link>
      <router-link v-if="auth.user.role === 'admin'" to="/admin">Admin</router-link>
      <router-link to="/change-password">Change password</router-link>
      <span class="spacer"></span>
      <span>{{ auth.user.name }} ({{ auth.user.role }})</span>
      <button @click="doLogout">Logout</button>
    </template>
    <template v-else>
      <span class="spacer"></span>
      <router-link to="/login">Login</router-link>
      <router-link to="/register">Register</router-link>
    </template>
  </nav>
  <main><router-view /></main>
</template>
