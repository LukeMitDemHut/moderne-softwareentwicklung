import { describe, expect, it, vi } from 'vitest'

import { useOnlineStatus } from '../useOnlineStatus'

describe('useOnlineStatus', () => {
  it('starts undetermined and reports offline when the backend cannot be reached', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('connection refused')))

    const { online, check } = useOnlineStatus()
    expect(online.value).toBeNull()

    await check()

    expect(online.value).toBe(false)
  })

  it('reports offline when the probe hangs beyond the timeout', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockImplementation((_url, init) => {
        return new Promise((_resolve, reject) => {
          init.signal.addEventListener('abort', () =>
            reject(new DOMException('The operation was aborted', 'AbortError')),
          )
        })
      }),
    )

    const { online, check } = useOnlineStatus({ timeoutMs: 10 })

    await check()

    expect(online.value).toBe(false)
  })
})
