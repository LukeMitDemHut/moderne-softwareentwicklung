<script setup lang="ts">
import { ref } from 'vue'

const title = ref('')
const startDate = ref('')
const endDate = ref('')
</script>

<template>
  <v-container max-width="600">
    <h1>Plan a new journey</h1>
    <v-form @submit.prevent>
      <v-text-field v-model="title" name="title" label="Title" />
      <v-text-field v-model="startDate" name="start_date" label="Start date" type="date" />
      <v-text-field v-model="endDate" name="end_date" label="End date" type="date" />
      <v-btn type="submit" color="primary">Create journey</v-btn>
    </v-form>
  </v-container>
</template>
