import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import { createVuetify } from 'vuetify'

import router from '@/router'
import CreateJourneyView from '../CreateJourneyView.vue'

describe('CreateJourneyView', () => {
  it('shows a field for title, start date and end date and a submit button', () => {
    const wrapper = mount(CreateJourneyView, { global: { plugins: [createVuetify()] } })

    expect(wrapper.find('input[name="title"]').exists()).toBe(true)
    expect(wrapper.find('input[name="start_date"]').exists()).toBe(true)
    expect(wrapper.find('input[name="end_date"]').exists()).toBe(true)
    expect(wrapper.find('button[type="submit"]').text()).toBe('Create journey')
  })

  it('is reachable at /journeys/new', () => {
    expect(router.resolve('/journeys/new').name).toBe('create-journey')
  })
})
