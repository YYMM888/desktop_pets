<template>
  <Transition name="fade">
    <div v-if="message" class="status-bubble">
      {{ message }}
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  behavior: string
  stats: { hunger: number; energy: number; happiness: number; health: number }
}>()

const message = computed(() => {
  switch (props.behavior) {
    case 'hungry':
      return '🍖 I\'m hungry...'
    case 'sleepy':
      return '💤 So sleepy...'
    case 'sad':
      return '😢 Play with me...'
    case 'happy':
      return '😊'
    case 'eating':
      return '🍽️ Yum!'
    case 'playing':
      return '🎾 Fun!'
    case 'sleeping':
      return '💤 Zzz...'
    default:
      return ''
  }
})
</script>

<style scoped>
.status-bubble {
  position: absolute;
  top: 5px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  padding: 4px 10px;
  font-size: 12px;
  white-space: nowrap;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  pointer-events: none;
}

.fade-enter-active, .fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
</style>
