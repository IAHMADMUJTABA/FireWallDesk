<script setup>
import RiskBadge from './RiskBadge.vue'

defineProps(['rows', 'admin'])

const emit = defineEmits(['cancel', 'approve', 'reject', 'revoke'])

function formatDate(dateString) {

  if (!dateString) return '-'

  return new Date(dateString).toLocaleString()
}
</script>

<template>
  <p v-if="rows.length === 0" class="muted">No requests found.</p>

  <table v-else>
    <thead>
      <tr>
        <th>ID</th>

        <th>Host</th>
        <th>Port</th>

        <th>Proto</th>
        <th>Service</th>

        <th>Source IP</th>
        <th>Risk</th>
        <th>Status</th>

        <th>Expires</th>
        <th>Reason</th>

        <th>Action</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="req in rows" :key="req.id">

        <td>{{ req.id }}</td>

        <td>{{ req.host_ip }}</td>

        <td>{{ req.port }}</td>

        <td>{{ req.protocol }}</td>

        <td>{{ req.service_name }}</td>

        <td>{{ req.source_ip }}</td>

        <td><RiskBadge :level="req.risk_level" /></td>

        <td class="status">

          {{ req.status }}
          <span v-if="req.reject_reason" class="muted">({{ req.reject_reason }})</span>

        </td>
        <td>{{ formatDate(req.expires_at) }}</td>

        <td>{{ req.reason }}</td>
        <td>
          <div v-if="admin">

            <button v-if="req.status === 'pending'" class="small" @click="emit('approve', req.id)">Approve</button>

            <button v-if="req.status === 'pending'" class="small" @click="emit('reject', req.id)">Reject</button>
            
            <button v-if="req.status === 'approved'" class="small" @click="emit('revoke', req.id)">Revoke</button>
          </div>
          <button v-else-if="req.status === 'pending'" class="small" @click="emit('cancel', req.id)">Cancel</button>
        </td>
      </tr>
    </tbody>
  </table>
</template>