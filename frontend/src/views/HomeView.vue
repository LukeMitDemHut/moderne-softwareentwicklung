<template>
  <v-container max-width="600">
    <h1>Welcome to SQR</h1>
    <p class="my-4">Your companion for planning and experiencing journeys.</p>
    <v-btn :to="{ name: 'create-journey' }" color="primary">Plan a new journey</v-btn>
  </v-container>
</template>
