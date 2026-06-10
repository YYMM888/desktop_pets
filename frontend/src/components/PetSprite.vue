<template>
  <div class="pet-sprite" :class="[`state-${behavior}`, { animating: isAnimating }]">
    <div class="pet-body">
      <div class="pet-ears">
        <div class="ear left"></div>
        <div class="ear right"></div>
      </div>
      <div class="pet-face">
        <div class="eyes">
          <div class="eye left" :class="{ closed: behavior === 'sleeping' }"></div>
          <div class="eye right" :class="{ closed: behavior === 'sleeping' }"></div>
        </div>
        <div class="mouth" :class="mouthClass"></div>
      </div>
      <div class="pet-tail" :class="{ wagging: isAnimating || behavior === 'happy' }"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  behavior: string
  isAnimating: boolean
}>()

const mouthClass = computed(() => {
  switch (props.behavior) {
    case 'happy':
    case 'playing':
      return 'smile'
    case 'eating':
      return 'open'
    case 'hungry':
    case 'sad':
      return 'frown'
    case 'sleeping':
      return 'neutral'
    default:
      return 'neutral'
  }
})
</script>

<style scoped>
.pet-sprite {
  width: 120px;
  height: 120px;
  position: relative;
  transition: transform 0.3s ease;
}

.pet-sprite.animating {
  animation: bounce 0.5s ease infinite;
}

.pet-body {
  width: 80px;
  height: 70px;
  background: #ffb347;
  border-radius: 50% 50% 40% 40%;
  position: absolute;
  bottom: 10px;
  left: 50%;
  transform: translateX(-50%);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
}

.pet-ears {
  position: absolute;
  top: -15px;
  width: 100%;
}

.ear {
  width: 20px;
  height: 25px;
  background: #ffb347;
  position: absolute;
  border-radius: 50% 50% 0 0;
}

.ear.left {
  left: 10px;
  transform: rotate(-15deg);
}

.ear.right {
  right: 10px;
  transform: rotate(15deg);
}

.pet-face {
  position: absolute;
  top: 15px;
  left: 50%;
  transform: translateX(-50%);
  width: 60px;
  height: 40px;
}

.eyes {
  display: flex;
  justify-content: space-between;
  padding: 0 8px;
}

.eye {
  width: 10px;
  height: 10px;
  background: #333;
  border-radius: 50%;
  transition: all 0.3s;
}

.eye.closed {
  height: 2px;
  border-radius: 2px;
  margin-top: 4px;
}

.mouth {
  width: 12px;
  height: 6px;
  margin: 5px auto 0;
  transition: all 0.3s;
}

.mouth.neutral {
  border-bottom: 2px solid #333;
  border-radius: 0;
}

.mouth.smile {
  border: 2px solid #333;
  border-top: none;
  border-radius: 0 0 50% 50%;
  height: 8px;
}

.mouth.frown {
  border: 2px solid #333;
  border-bottom: none;
  border-radius: 50% 50% 0 0;
}

.mouth.open {
  width: 10px;
  height: 10px;
  background: #333;
  border-radius: 50%;
}

.pet-tail {
  width: 8px;
  height: 30px;
  background: #ffb347;
  position: absolute;
  bottom: 5px;
  right: -5px;
  border-radius: 4px;
  transform-origin: bottom center;
  transform: rotate(-20deg);
  transition: transform 0.3s;
}

.pet-tail.wagging {
  animation: wag 0.4s ease-in-out infinite alternate;
}

.state-hungry .pet-body {
  background: #ffa07a;
}

.state-sleepy .pet-body,
.state-sleeping .pet-body {
  background: #b0c4de;
}

.state-happy .pet-body,
.state-playing .pet-body {
  background: #98fb98;
}

.state-sad .pet-body {
  background: #d3d3d3;
}

@keyframes bounce {
  0%, 100% { transform: translateX(-50%) translateY(0); }
  50% { transform: translateX(-50%) translateY(-5px); }
}

@keyframes wag {
  from { transform: rotate(-30deg); }
  to { transform: rotate(10deg); }
}
</style>
