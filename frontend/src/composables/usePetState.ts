import { ref, onUnmounted } from 'vue'
import { useApi } from './useApi'
import { usePetStore } from '../stores/petStore'
import type { PetState, BehaviorInfo } from '../types/pet'

export function usePetState() {
  const api = useApi()
  const store = usePetStore()
  let pollTimer: ReturnType<typeof setInterval> | null = null

  async function fetchState() {
    try {
      const state = await api.get<PetState>('/pet/state')
      store.setState(state)
    } catch (e) {
      store.setError((e as Error).message)
    }
  }

  async function fetchBehavior() {
    try {
      const behavior = await api.get<BehaviorInfo>('/pet/behavior')
      store.setBehavior(behavior)
    } catch (e) {
      store.setError((e as Error).message)
    }
  }

  function startPolling(intervalMs = 2000) {
    fetchState()
    fetchBehavior()
    pollTimer = setInterval(() => {
      fetchState()
      fetchBehavior()
    }, intervalMs)
  }

  function stopPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  onUnmounted(stopPolling)

  return {
    fetchState,
    fetchBehavior,
    startPolling,
    stopPolling,
  }
}
