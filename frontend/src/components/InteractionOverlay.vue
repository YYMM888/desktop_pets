<template>
  <div
    class="interaction-overlay"
    @mousedown="onMouseDown"
    @mouseup="onMouseUp"
    @mousemove="onMouseMove"
  ></div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const emit = defineEmits<{
  'click-pet': [x: number, y: number]
  'drag-pet': [x: number, y: number, duration: number]
}>()

const isDragging = ref(false)
const dragStartTime = ref(0)
const dragStartPos = ref({ x: 0, y: 0 })
const DRAG_THRESHOLD = 5

function onMouseDown(e: MouseEvent) {
  isDragging.value = false
  dragStartTime.value = Date.now()
  dragStartPos.value = { x: e.clientX, y: e.clientY }
}

function onMouseMove(e: MouseEvent) {
  if (dragStartTime.value === 0) return

  const dx = e.clientX - dragStartPos.value.x
  const dy = e.clientY - dragStartPos.value.y
  if (Math.abs(dx) > DRAG_THRESHOLD || Math.abs(dy) > DRAG_THRESHOLD) {
    isDragging.value = true

    if (window.pywebview) {
      window.pywebview.api.set_position(e.screenX - 150, e.screenY - 150)
    }
  }
}

function onMouseUp(e: MouseEvent) {
  if (isDragging.value) {
    const duration = Date.now() - dragStartTime.value
    emit('drag-pet', e.clientX, e.clientY, duration)
  } else if (dragStartTime.value > 0) {
    emit('click-pet', e.clientX, e.clientY)
  }
  isDragging.value = false
  dragStartTime.value = 0
}
</script>

<style scoped>
.interaction-overlay {
  position: absolute;
  inset: 0;
  cursor: pointer;
  z-index: 10;
}
</style>
