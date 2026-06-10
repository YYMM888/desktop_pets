import { ref, computed, onUnmounted } from 'vue'

const FRAME_RATE = 12
const FRAME_INTERVAL = 1000 / FRAME_RATE

export function useAnimation() {
  const currentFrame = ref(0)
  const totalFrames = ref(4)
  const isPlaying = ref(true)
  let animTimer: ReturnType<typeof setInterval> | null = null

  function start(frames: number = 4) {
    totalFrames.value = frames
    currentFrame.value = 0
    isPlaying.value = true
    stop()
    animTimer = setInterval(() => {
      if (isPlaying.value) {
        currentFrame.value = (currentFrame.value + 1) % totalFrames.value
      }
    }, FRAME_INTERVAL)
  }

  function stop() {
    if (animTimer) {
      clearInterval(animTimer)
      animTimer = null
    }
  }

  function pause() {
    isPlaying.value = false
  }

  function resume() {
    isPlaying.value = true
  }

  onUnmounted(stop)

  const frameIndex = computed(() => currentFrame.value)

  return {
    currentFrame: frameIndex,
    totalFrames,
    isPlaying,
    start,
    stop,
    pause,
    resume,
  }
}
