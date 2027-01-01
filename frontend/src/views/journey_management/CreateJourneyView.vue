<script setup lang="ts">
import { ref } from 'vue'

const CREATE_JOURNEY_URL = '/api/journey_management/create_journey'

const title = ref('')
const startDate = ref('')
const endDate = ref('')
const successMessage = ref('')
const errorMessage = ref('')

async function submit() {
  successMessage.value = ''
  errorMessage.value = ''

  try {
    const response = await fetch(CREATE_JOURNEY_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: title.value,
        start_date: startDate.value,
        end_date: endDate.value,
      }),
    })
    const body = await response.json()

    if (response.ok) {
      successMessage.value = `Journey "${body.title}" created`
      title.value = ''
      startDate.value = ''
      endDate.value = ''
    } else if (typeof body.detail === 'string') {
      errorMessage.value = body.detail
    } else {
      errorMessage.value = 'Please fill in all fields'
    }
  } catch {
    errorMessage.value = 'Something went wrong. Please try again.'
  }
}

</script>

<template>
  <v-container max-width="600">
    <h1>Plan a new journey</h1>
    <v-alert v-if="successMessage" type="success" :icon="false" class="my-4">
      {{ successMessage }}
    </v-alert>
    <v-alert v-if="errorMessage" type="error" :icon="false" class="my-4">
      {{ errorMessage }}
    </v-alert>
    <v-form @submit.prevent="submit">
      <v-text-field v-model="title" name="title" label="Title" />
      <v-text-field v-model="startDate" name="start_date" label="Start date" type="date" />
      <v-text-field v-model="endDate" name="end_date" label="End date" type="date" />
      <v-btn type="submit" color="primary">Create journey</v-btn>
    </v-form>
  </v-container>
</template>
