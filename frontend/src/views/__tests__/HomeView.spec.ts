import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import { createVuetify } from 'vuetify'

import router from '@/router'
import HomeView from '../HomeView.vue'

describe('HomeView', () => {
  it('links to the create journey form', () => {
    const wrapper = mount(HomeView, { global: { plugins: [router, createVuetify()] } })

    const link = wrapper.find('a[href="/journeys/new"]')
    expect(link.exists()).toBe(true)
    expect(link.text()).toBe('Plan a new journey')
  })
})
