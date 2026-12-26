<script setup>

import { ref, onMounted } from 'vue'

import { api } from '../api'

import RequestTable from '../components/RequestTable.vue'

const requests = ref([])

const selectedStatus = ref('')

const error = ref('')

async function loadRequests() {

  error.value = ''
  try {

    let url = '/requests'

    if (selectedStatus.value !== '')
     {
      url = '/requests?status=' + selectedStatus.value
    }

    requests.value = await api.get(url)

  } 
  
  catch (err) {
    error.value = err.message
  }
}

async function cancelRequest(id) {

  error.value = ''

  try {

    await api.patch('/requests/' + id + '/cancel')


    await loadRequests()

  } 
  
  catch (err) {

    error.value = err.message
  }
}

onMounted(() => {

  loadRequests()

})

</script>

<template>

  <div class="card">

    <h2>My Requests</h2>

    <label>Filter by Status</label>

    <select v-model="selectedStatus" @change="loadRequests" style="max-width: 200px">

      <option value="">All</option>

      <option>pending</option>
      <option>approved</option>

      <option>rejected</option>
      <option>cancelled</option>

      <option>revoked</option>
      <option>expired</option>

    </select>

    <p v-if="error" class="error">{{ error }}</p>

    <RequestTable :rows="requests" @cancel="cancelRequest" />
    
  </div>
</template>