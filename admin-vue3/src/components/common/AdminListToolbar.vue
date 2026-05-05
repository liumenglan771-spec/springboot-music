<template>
  <el-row class="ad" :style="{ justifyContent }">
    <el-form-item>
      <admin-action-button
        v-if="showAdd"
        type="success"
        :icon-flag="iconFlag"
        :icon-position="iconPosition"
        icon-name="el-icon-plus"
        :font-flag="fontFlag"
        :label="addLabel"
        @click="$emit('add')"
      />
      <admin-action-button
        v-if="showDelete"
        type="danger"
        :disabled="deleteDisabled"
        :icon-flag="iconFlag"
        :icon-position="iconPosition"
        icon-name="el-icon-delete"
        :font-flag="fontFlag"
        :label="deleteLabel"
        @click="$emit('delete')"
      />
    </el-form-item>
  </el-row>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  position: {
    type: [String, Number],
    default: "1",
  },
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
  showAdd: {
    type: Boolean,
    default: true,
  },
  showDelete: {
    type: Boolean,
    default: false,
  },
  deleteDisabled: {
    type: Boolean,
    default: false,
  },
  addLabel: {
    type: String,
    default: "新增",
  },
  deleteLabel: {
    type: String,
    default: "删除",
  },
});

defineEmits(["add", "delete"]);

const justifyContent = computed(() => {
  if (`${props.position}` === "2") return "center";
  if (`${props.position}` === "3") return "flex-end";
  return "flex-start";
});
</script>
