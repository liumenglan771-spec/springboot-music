<template>
  <div class="admin-shell">
    <index-header />
    <div class="admin-layout">
      <index-aside />
      <index-main />
    </div>
  </div>
</template>

<script setup>
import IndexHeader from "@/components/index/IndexHeader.vue";
import IndexAside from "@/components/index/IndexAsideStatic.vue";
import IndexMain from "@/components/index/IndexMain.vue";
</script>

<style lang="scss" scoped>
.admin-shell {
  min-height: 100vh;
  background:
    radial-gradient(circle at top left, rgba(59, 130, 246, 0.08), transparent 20%),
    radial-gradient(circle at right 15%, rgba(14, 165, 233, 0.08), transparent 18%),
    linear-gradient(180deg, #eff4fb, #e9f0f8);
}

.admin-layout {
  display: grid;
  grid-template-columns: 288px minmax(0, 1fr);
  min-height: calc(100vh - 76px);
}

@media (max-width: 1100px) {
  .admin-layout {
    grid-template-columns: 1fr;
  }
}
</style>
