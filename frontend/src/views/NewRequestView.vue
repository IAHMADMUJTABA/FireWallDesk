<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()

const hostIp = ref('')

const port = ref('')

const protocol = ref('TCP')

const serviceName = ref('')

const sourceIp = ref('')

const durationHours = ref(24)

const reason = ref('')

const error = ref('')

const loading = ref(false)

async function submitForm() {

  error.value = ''
  loading.value = true

  const payload = {

    host_ip: hostIp.value,

    port: Number(port.value),

    protocol: protocol.value,

    service_name: serviceName.value,

    source_ip: sourceIp.value,

    duration_hours: Number(durationHours.value),
    reason: reason.value
  }

  try {

    await api.post('/requests', payload)

    router.push('/requests')
  } 
  
  catch (err) {

    error.value = err.message
  }

  loading.value = false
}
</script>

<template>
  <div class="card">

    <h2>New Port Request</h2>

    <form @submit.prevent="submitForm">

      <div class="row">

        <div>

          <label>Host IP (server to open)</label>

          <input v-model="hostIp" required placeholder="192.168.64.20" />
        </div>

        <div>
          <label>Port</label>

          <input v-model="port" type="number" min="1" max="65535" required />
        </div>

        <div>

          <label>Protocol</label>

          <select v-model="protocol">

            <option>TCP</option>

            <option>UDP</option>

          </select>

        </div>

      </div>

      <div class="row">

        <div>

          <label>Service Name</label>

          <input v-model="serviceName" required maxlength="100" placeholder="web app" />

        </div>
        <div>
          <label>Source IP (who needs access)</label>

          <input v-model="sourceIp" required placeholder="192.168.64.1" />

        </div>
        <div>

          <label>Duration (hours)</label>

          <input v-model="durationHours" type="number" min="1" max="720" required />

        </div>
      </div>

      <label>Reason (min 5 characters)</label>

      <textarea v-model="reason" rows="3" required minlength="5" maxlength="1000"></textarea>

      <button class="primary" :disabled="loading">Submit Request</button>
      
      <p v-if="error" class="error">{{ error }}</p>
    </form>
  </div>
</template>