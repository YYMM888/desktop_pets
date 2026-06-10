<template>
  <div v-if="visible" class="feed-menu" :style="{ left: position.x + 'px', top: position.y + 'px' }">
    <div
      v-for="action in store.availableActions"
      :key="action.id"
      class="menu-item"
      @click="onAction(action.id)"
    >
      <span class="menu-icon">{{ getIcon(action.icon) }}</span>
      <span class="menu-label">{{ action.label }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted } from 'vue'
import { usePetStore } from '../stores/petStore'
import { useInteraction } from '../composables/useInteraction'

const props = defineProps<{
  position: { x: number; y: number }
}>()

const emit = defineEmits<{
  close: []
}>()

const store = usePetStore()
const { triggerAction } = useInteraction()

const visible = computed(() => true)

function getIcon(icon: string): string {
  const icons: Record<string, string> = {
    food: '🍖',
    ball: '🎾',
    hand: '✋',
    moon: '🌙',
  }
  return icons[icon] || '⭐'
}

function onAction(actionId: string) {
  triggerAction(actionId)
  emit('close')
}

function onClickOutside(e: MouseEvent) {
  emit('close')
}

onMounted(() => {
  setTimeout(() => document.addEventListener('click', onClickOutside), 100)
})

onUnmounted(() => {
  document.removeEventListener('click', onClickOutside)
})
</script>

<style scoped>
.feed-menu {
  position: fixed;
  background: rgba(255, 255, 255, 0.98);
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  padding: 4px 0;
  min-width: 120px;
  z-index: 100;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  cursor: pointer;
  transition: background 0.15s;
  font-size: 13px;
}

.menu-item:hover {
  background: rgba(0, 0, 0, 0.06);
}

.menu-icon {
  font-size: 16px;
}

.menu-label {
  color: #333;
}
</style>
