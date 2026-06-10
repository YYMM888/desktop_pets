export interface PetStats {
  hunger: number
  energy: number
  happiness: number
  health: number
}

export interface PetInfo {
  id: string
  name: string
  species: string
  birth_date: string | null
  age_days: number
}

export interface BehaviorSnapshot {
  current_state: string
  previous_state: string
  state_entered_at: string | null
  animation_variant: number
}

export interface PetMeta {
  total_interactions: number
  times_fed: number
  times_played: number
  longest_session_minutes: number
}

export interface PetState {
  version: number
  last_updated: string | null
  pet: PetInfo
  stats: PetStats
  behavior: BehaviorSnapshot
  meta: PetMeta
}

export interface Action {
  id: string
  label: string
  icon: string
  cooldown_seconds: number
  effects: {
    hunger: number
    energy: number
    happiness: number
    health: number
  }
  triggers_behavior: string
  animation_duration_ms: number
}

export interface BehaviorInfo {
  current_state: string
  available_actions: Action[]
  animation_variant: number
}

export interface ApiResponse<T = unknown> {
  status: string
  data: T
  error?: string
}
