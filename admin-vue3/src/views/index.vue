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
  background: #f4f7fb;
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
