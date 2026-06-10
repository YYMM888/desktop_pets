<template>
  <div class="pet-canvas" @contextmenu.prevent="onRightClick">
    <PetSprite :behavior="store.currentBehavior" :is-animating="store.isAnimating" />
    <StatusBubble :behavior="store.currentBehavior" :stats="store.stats" />
    <InteractionOverlay @click-pet="onClickPet" @drag-pet="onDragPet" />
  </div>
</template>

<script setup lang="ts">
import { usePetStore } from '../stores/petStore'
import { useInteraction } from '../composables/useInteraction'
import PetSprite from './PetSprite.vue'
import StatusBubble from './StatusBubble.vue'
import InteractionOverlay from './InteractionOverlay.vue'

const store = usePetStore()
const { recordClick, recordDrag, triggerAction } = useInteraction()

const emit = defineEmits<{
  menu: [{ x: number; y: number }]
}>()

function onClickPet(x: number, y: number) {
  recordClick(x, y, 'pet')
  triggerAction('pet')
}

function onDragPet(x: number, y: number, duration: number) {
  recordDrag(x, y, duration)
}

function onRightClick(e: MouseEvent) {
  emit('menu', { x: e.clientX, y: e.clientY })
}
</script>

<style scoped>
.pet-canvas {
  width: 100%;
  height: 100%;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
