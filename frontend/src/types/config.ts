export interface WindowConfig {
  always_on_top: boolean
  start_minimized: boolean
  position_x: number
  position_y: number
  width: number
  height: number
  opacity: number
}

export interface AppConfig {
  version: number
  pet: { name: string; species: string }
  window: WindowConfig
  behavior: {
    decay_interval_seconds: number
    hunger_rate: number
    energy_rate: number
    happiness_rate: number
  }
}
