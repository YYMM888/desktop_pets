/// <reference types="vite/client" />

interface Window {
  pywebview?: {
    api: {
      get_position(): Promise<{ x: number; y: number }>
      set_position(x: number, y: number): Promise<void>
    }
  }
}
