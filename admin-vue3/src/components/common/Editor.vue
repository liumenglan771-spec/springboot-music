<template>
  <el-input
    class="editor"
    type="textarea"
    :rows="12"
    :model-value="modelValue"
    @update:model-value="emit('update:modelValue', $event)"
  />
</template>

<script setup>
defineProps({
  modelValue: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue'])
</script>

<style scoped>
.editor {
  line-height: normal !important;
}
</style>
