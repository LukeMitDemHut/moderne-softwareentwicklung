import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import CreateJourneyView from '../views/journey_management/CreateJourneyView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/journeys/new',
      name: 'create-journey',
      component: CreateJourneyView,
    },
  ],
})

export default router
