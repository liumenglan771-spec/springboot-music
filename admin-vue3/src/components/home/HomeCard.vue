<template>
  <el-card class="box-card">
    <template #header>
      <div class="header">
        <span>{{ title }}</span>
        <span>
          <el-tag size="small" :type="titleTag">{{ titleUnit }}</el-tag>
        </span>
      </div>
    </template>
    <div class="content">
      {{ content }}&nbsp;&nbsp;
      <span class="unit">{{ contentUnit }}</span>
    </div>
    <div class="bottom">
      <span>{{ bottomTitle }}</span>
      <span>
        {{ bottomContent }}
        <i :class="bottomIcon"></i>
      </span>
    </div>
  </el-card>
</template>

<script setup>
defineProps({
  title: String,
  titleTag: String,
  titleUnit: String,
  content: [String, Number],
  contentUnit: String,
  bottomTitle: String,
  bottomContent: [String, Number],
  bottomIcon: String
})
</script>

<style lang="scss" scoped>
.box-card {
  margin-right: 10px;

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .content {
    font-size: 30px;
    font-weight: 700;
    color: #666;
    text-align: center;

    .unit {
      font-size: 16px;
    }
  }

  .bottom {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 10px;
  }
}
</style>
