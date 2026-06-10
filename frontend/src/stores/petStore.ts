import { defineStore } from 'pinia'
import type { PetState, BehaviorInfo, Action } from '../types/pet'

interface PetStoreState {
  state: PetState | null
  behavior: BehaviorInfo | null
  isLoading: boolean
  isAnimating: boolean
  animationEndTime: number
  error: string | null
}

export const usePetStore = defineStore('pet', {
  state: (): PetStoreState => ({
    state: null,
    behavior: null,
    isLoading: false,
    isAnimating: false,
    animationEndTime: 0,
    error: null,
  }),

  getters: {
    currentBehavior(): string {
      return this.behavior?.current_state || this.state?.behavior.current_state || 'idle'
    },
    petName(): string {
      return this.state?.pet.name || 'Pet'
    },
    stats() {
      return this.state?.stats || { hunger: 0, energy: 0, happiness: 0, health: 0 }
    },
    availableActions(): Action[] {
      return this.behavior?.available_actions || []
    },
  },

  actions: {
    setState(state: PetState) {
      this.state = state
      this.error = null
    },
    setBehavior(behavior: BehaviorInfo) {
      this.behavior = behavior
    },
    setError(error: string) {
      this.error = error
    },
    setAnimating(value: boolean, durationMs?: number) {
      this.isAnimating = value
      if (value && durationMs) {
        this.animationEndTime = Date.now() + durationMs
        setTimeout(() => {
          this.isAnimating = false
        }, durationMs)
      }
    },
  },
})
