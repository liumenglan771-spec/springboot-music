<template>
  <img v-if="iconUrl" :src="iconUrl" :class="svgClass" aria-hidden="true" />
</template>

<script setup>
import { computed } from 'vue'

const modules = import.meta.glob('../../icons/svg/svg/*.svg', {
  eager: true,
  import: 'default'
})

const iconMap = Object.entries(modules).reduce((acc, [file, url]) => {
  const match = file.match(/\/([^/]+)\.svg$/)
  if (match) {
    acc[match[1]] = url
  }
  return acc
}, {})

const props = defineProps({
  iconClass: {
    type: String,
    required: true
  },
  className: {
    type: String,
    default: ''
  }
})

const iconUrl = computed(() => iconMap[props.iconClass] || '')
const svgClass = computed(() => (props.className ? `svg-icon ${props.className}` : 'svg-icon'))
</script>

<style scoped>
.svg-icon {
  width: 1em;
  height: 1em;
  vertical-align: -0.15em;
  overflow: hidden;
}
</style>
