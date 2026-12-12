import { reactive } from 'vue'
import { api } from './api'
export const auth = reactive({ user: null, loaded: false })
export async function loadMe() {
  try {
    auth.user = await api.get('/auth/me')
  } catch (e) {
    auth.user = null
  }
  auth.loaded = true
}
export async function logout() {
  try {
    await api.post('/auth/logout')
  } catch (e) {}
  auth.user = null
}