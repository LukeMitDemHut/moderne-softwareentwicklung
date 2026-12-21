import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'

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

  it('reports offline via the data attribute when the probe fails', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('connection refused')))

    const wrapper = mount(App, { global: { plugins: [router, createVuetify()] } })

    await vi.waitFor(() => expect(wrapper.attributes('data-online')).toBe('false'))
  })
})
