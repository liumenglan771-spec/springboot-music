<template>
  <el-form-item>
    <admin-action-button
      type="success"
      :icon-flag="iconFlag"
      :icon-position="iconPosition"
      icon-name="el-icon-search"
      :font-flag="fontFlag"
      :label="searchLabel"
      @click="$emit('search')"
    />
    <admin-action-button
      type="warning"
      plain
      :label="resetLabel"
      @click="$emit('reset')"
    />
  </el-form-item>
</template>

<script setup>
defineProps({
  iconFlag: {
    type: [String, Number],
    default: "1",
  },
  iconPosition: {
    type: [String, Number],
    default: "1",
  },
  fontFlag: {
    type: [String, Number],
    default: "1",
  },
  searchLabel: {
    type: String,
    default: "查询",
  },
  resetLabel: {
    type: String,
    default: "重置",
  },
});

defineEmits(["search", "reset"]);
</script>
