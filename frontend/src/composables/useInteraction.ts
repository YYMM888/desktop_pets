import { useApi } from './useApi'
import { usePetStore } from '../stores/petStore'
import type { InteractionEvent } from '../types/interaction'

export function useInteraction() {
  const api = useApi()
  const store = usePetStore()

  async function recordClick(x: number, y: number, subtype?: string) {
    const event: InteractionEvent = {
      event_type: 'click',
      event_subtype: subtype || null,
      position: { x, y },
    }
    await api.post('/interactions', event)
  }

  async function recordDrag(x: number, y: number, durationMs: number) {
    const event: InteractionEvent = {
      event_type: 'drag',
      position: { x, y },
      duration_ms: durationMs,
    }
    await api.post('/interactions', event)
  }

  async function triggerAction(actionId: string) {
    try {
      const result = await api.post<{ to_state: string; animation_duration_ms: number }>(
        '/pet/behavior/trigger',
        { action_id: actionId }
      )
      store.setAnimating(true, result.animation_duration_ms)
    } catch (e) {
      store.setError((e as Error).message)
    }
  }

  return {
    recordClick,
    recordDrag,
    triggerAction,
  }
}
