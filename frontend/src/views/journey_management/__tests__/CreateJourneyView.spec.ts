import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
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

describe('CreateJourneyView submit', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  function stubBackend(status: number, body: unknown) {
    const fetchMock = vi
      .fn<typeof fetch>()
      .mockResolvedValue(new Response(JSON.stringify(body), { status }))
    vi.stubGlobal('fetch', fetchMock)
    return fetchMock
  }

  async function submitForm() {
    const wrapper = mount(CreateJourneyView, { global: { plugins: [createVuetify()] } })
    await wrapper.find('input[name="title"]').setValue('Lisbon')
    await wrapper.find('input[name="start_date"]').setValue('2027-05-01')
    await wrapper.find('input[name="end_date"]').setValue('2027-05-05')
    await wrapper.find('form').trigger('submit')
    await flushPromises()
    return wrapper
  }

  it('sends the journey to the backend and confirms it', async () => {
    const fetchMock = stubBackend(201, { title: 'Lisbon' })

    const wrapper = await submitForm()

    expect(fetchMock).toHaveBeenCalledWith('/api/journey_management/create_journey', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: 'Lisbon',
        start_date: '2027-05-01',
        end_date: '2027-05-05',
      }),
    })
    expect(wrapper.text()).toContain('Journey "Lisbon" created')
  })

  it('shows the reason when the backend rejects the journey', async () => {
    stubBackend(422, { detail: 'Start date must be in the future' })

    const wrapper = await submitForm()

    expect(wrapper.text()).toContain('Start date must be in the future')
  })

  it('asks for complete data when the backend cannot read a field', async () => {
    stubBackend(422, { detail: [{ msg: 'Input should be a valid date' }] })

    const wrapper = await submitForm()

    expect(wrapper.text()).toContain('Please fill in all fields')
  })

  it('shows a general message when the backend cannot be reached', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('connection refused')))

    const wrapper = await submitForm()

    expect(wrapper.text()).toContain('Something went wrong. Please try again.')
  })
})
