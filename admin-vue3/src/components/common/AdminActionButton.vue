<template>
  <el-button v-bind="$attrs">
    <el-icon v-if="leadingIcon">
      <component :is="leadingIcon" />
    </el-icon>
    <span v-if="buttonText">{{ buttonText }}</span>
    <el-icon v-if="trailingIcon">
      <component :is="trailingIcon" />
    </el-icon>
  </el-button>
</template>

<script setup>
import { computed } from "vue";

import {
  resolveButtonIcon,
  resolveButtonText,
  resolveTrailingButtonIcon,
} from "@/utils/adminList";

defineOptions({
  inheritAttrs: false,
});

const props = defineProps({
  fontFlag: {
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
  iconName: {
    type: String,
    default: "",
  },
  label: {
    type: String,
    default: "",
  },
});

const leadingIcon = computed(() =>
  resolveButtonIcon(props.iconFlag, props.iconPosition, props.iconName),
);
const trailingIcon = computed(() =>
  resolveTrailingButtonIcon(props.iconFlag, props.iconPosition, props.iconName),
);
const buttonText = computed(() => resolveButtonText(props.fontFlag, props.label));
</script>
