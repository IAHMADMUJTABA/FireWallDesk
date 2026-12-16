<script setup>

defineProps(['level'])

</script>

<template>

  <span class="badge" :class="level">

    {{ level }}

  </span>
</template>