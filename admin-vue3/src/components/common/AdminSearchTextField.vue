<template>
  <el-form-item :class="itemClass" :label="displayLabel">
    <el-input
      :model-value="modelValue"
      :prefix-icon="prefixIcon"
      :suffix-icon="suffixIcon"
      :placeholder="placeholder"
      :clearable="clearable"
      @update:model-value="$emit('update:modelValue', $event)"
    />
  </el-form-item>
</template>

<script setup>
import { computed } from "vue";

import { resolveInputIcon } from "@/utils/adminList";

const props = defineProps({
  modelValue: {
    type: String,
    default: "",
  },
  label: {
    type: String,
    default: "",
  },
  placeholder: {
    type: String,
    default: "",
  },
  contents: {
    type: Object,
    required: true,
  },
  clearable: {
    type: Boolean,
    default: true,
  },
  itemClass: {
    type: String,
    default: "",
  },
});

defineEmits(["update:modelValue"]);

const displayLabel = computed(() => (props.contents?.inputTitle == 1 ? props.label : ""));
const prefixIcon = computed(() => resolveInputIcon(props.contents, "prefix"));
const suffixIcon = computed(() => resolveInputIcon(props.contents, "suffix"));
</script>
