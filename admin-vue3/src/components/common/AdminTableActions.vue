<template>
  <div class="table-actions">
    <admin-action-button
      v-for="(action, index) in normalizedActions"
      :key="action.key ?? `${action.label}-${index}`"
      :type="action.type"
      :size="action.size ?? 'mini'"
      :plain="action.plain"
      :disabled="action.disabled"
      :icon-flag="action.iconFlag"
      :icon-position="action.iconPosition"
      :icon-name="action.iconName"
      :font-flag="action.fontFlag"
      :label="action.label"
      :title="action.title ?? action.label"
      @click="action.onClick?.()"
    />
  </div>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  actions: {
    type: Array,
    default: () => [],
  },
});

const normalizedActions = computed(() =>
  props.actions.filter((action) => action && action.show !== false),
);
</script>

<style scoped>
.table-actions {
  display: inline-flex;
  flex-wrap: wrap;
  justify-content: center;
}
</style>
