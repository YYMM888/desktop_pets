<template>
  <div class="app-container">
    <PetCanvas />
    <FeedMenu
      v-if="showMenu"
      :position="menuPosition"
      @close="showMenu = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import PetCanvas from './components/PetCanvas.vue'
import FeedMenu from './components/FeedMenu.vue'
import { usePetState } from './composables/usePetState'

const { startPolling } = usePetState()

const showMenu = ref(false)
const menuPosition = ref({ x: 0, y: 0 })

startPolling()
</script>

<style scoped>
.app-container {
  width: 100%;
  height: 100%;
  position: relative;
  background: transparent;
}
</style>
