export interface Position {
  x: number
  y: number
}

export interface InteractionEvent {
  event_type: string
  event_subtype?: string | null
  position?: Position | null
  duration_ms?: number | null
  action_id?: string | null
}

export interface InteractionRecord {
  id: number
  timestamp: string
  event_type: string
  event_subtype?: string | null
  position?: Position | null
  duration_ms?: number | null
  action_id?: string | null
}

export interface InteractionStats {
  total_count: number
  by_type: Record<string, number>
  last_interaction: string | null
}
