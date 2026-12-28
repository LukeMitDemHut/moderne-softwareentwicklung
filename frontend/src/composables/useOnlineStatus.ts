import { ref, type Ref } from 'vue'

const HEALTH_URL = '/api/health'
const DEFAULT_TIMEOUT_MS = 2000

export function useOnlineStatus(options?: { timeoutMs?: number }) {
  const online: Ref<boolean | null> = ref(null)

  async function check(): Promise<void> {
    try {
      const response = await fetch(HEALTH_URL, {
        signal: AbortSignal.timeout(options?.timeoutMs ?? DEFAULT_TIMEOUT_MS),
      })
      online.value = response.ok
    } catch {
      online.value = false
    }
  }

  return { online, check }
}
