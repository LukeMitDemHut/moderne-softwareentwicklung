import './assets/main.css'

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { createVuetify } from 'vuetify'
import 'vuetify/styles'

const app = createApp(App)

app.use(createVuetify())
app.use(router)

app.mount('#app')
