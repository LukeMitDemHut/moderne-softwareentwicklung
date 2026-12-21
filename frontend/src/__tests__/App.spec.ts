import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import App from '../App.vue'
import router from '@/router'
import { createVuetify } from 'vuetify'

// jsdom ships no ResizeObserver; Vuetify's layout observes one on mount.
class ResizeObserverStub {
  observe(): void {}
  unobserve(): void {}
  disconnect(): void {}
}
globalThis.ResizeObserver ??= ResizeObserverStub as unknown as typeof ResizeObserver

describe('App', () => {
  it('shows the product name in the app bar', () => {
    const wrapper = mount(App, { global: { plugins: [router, createVuetify()] } })

    const bar = wrapper.find('.v-app-bar')
    expect(bar.exists()).toBe(true)
    expect(bar.text()).toContain('SQR')
  })
})
