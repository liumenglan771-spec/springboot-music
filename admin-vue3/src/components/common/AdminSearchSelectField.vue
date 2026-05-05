<template>
  <el-form-item :class="itemClass" :label="label">
    <el-select
      class="admin-search-select"
      :model-value="modelValue"
      clearable
      :placeholder="placeholder"
      @update:model-value="$emit('update:modelValue', $event)"
    >
      <el-option
        v-for="item in options"
        :key="getOptionValue(item)"
        :label="getOptionLabel(item)"
        :value="getOptionValue(item)"
      />
    </el-select>
  </el-form-item>
</template>

<script setup>
const props = defineProps({
  modelValue: {
    type: [String, Number],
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
  options: {
    type: Array,
    default: () => [],
  },
  optionLabelKey: {
    type: String,
    default: "",
  },
  optionValueKey: {
    type: String,
    default: "",
  },
  itemClass: {
    type: String,
    default: "",
  },
});

defineEmits(["update:modelValue"]);

function getOptionLabel(item) {
  return props.optionLabelKey ? item?.[props.optionLabelKey] ?? "" : item;
}

function getOptionValue(item) {
  return props.optionValueKey ? item?.[props.optionValueKey] ?? "" : item;
}
</script>

<style scoped>
.admin-search-select {
  min-width: 128px;
}
</style>
