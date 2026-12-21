<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterView } from 'vue-router'
import { useOnlineStatus } from './composables/useOnlineStatus'

const { online, check } = useOnlineStatus()

onMounted(check)
</script>

<template>
  <v-app :data-online="online === null ? 'pending' : String(online)">
    <v-app-bar title="SQR" />
    <v-main>
      <RouterView />
    </v-main>
  </v-app>
</template>
