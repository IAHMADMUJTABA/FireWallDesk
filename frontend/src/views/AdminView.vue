<script setup>
import { ref, onMounted } from 'vue'

import { api } from '../api'

import RequestTable from '../components/RequestTable.vue'

const requests = ref([])

const stats = ref(null)

const ufwCommand = ref('')


const error = ref('')


async function loadAdminData() {

  error.value = ''

  try {

    requests.value = await api.get('/requests')

    stats.value = await api.get('/admin/stats')
  } 
  catch (err) {
  
    error.value = err.message
  }
}


async function updateRequest(id, payload) {
 
  error.value = ''
 
  ufwCommand.value = ''
 
  try {
 
    const result = await api.patch('/requests/' + id + '/' + payload.action, { note: payload.reject_reason })

 
    if (result.ufw_command) {
 
      ufwCommand.value = result.ufw_command
 
    }
 
    await loadAdminData()
 
  }
   catch (err) {
  
    error.value = err.message
  }
}


function approveRequest(id) {


  updateRequest(id, { action: 'approve' })
}


function revokeRequest(id) {

  updateRequest(id, { action: 'revoke' })
}

function rejectRequest(id) {

  const reason = window.prompt('Enter reject reason:')

  if (reason) {

    updateRequest(id, { action: 'reject', reject_reason: reason })

  }
}


onMounted(() => {

  loadAdminData()

})

</script>



<template>

  <div class="card">

    <h2>Admin: All Requests</h2>



    <p v-if="stats" class="muted">

      Pending {{ stats.pending }} · Approved {{ stats.approved }} · Rejected {{ stats.rejected }} · Users {{ stats.users }}

    </p>


    <p v-if="error" class="error">{{ error }}</p>


    <div v-if="ufwCommand">

      <span class="success">Done. Run this command on the server:</span>

      <code class="cmd">{{ ufwCommand }}</code>

    </div>

    <RequestTable

      :rows="requests"

      admin

      @approve="approveRequest"

      @reject="rejectRequest"
      @revoke="revokeRequest"
    />
  </div>
</template>