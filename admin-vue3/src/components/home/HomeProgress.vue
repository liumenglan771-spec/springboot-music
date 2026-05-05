<template>
  <div class="home-progress">
    <div class="title">月访问量</div>
    <div class="tip">同比上月增长</div>
    <el-progress
      class="progress"
      :text-inside="true"
      :stroke-width="24"
      :percentage="20"
      status="success"
    />

    <div class="title">月用户量</div>
    <div class="tip">同比上月增长</div>
    <el-progress
      class="progress"
      :text-inside="true"
      :stroke-width="24"
      :percentage="50"
      status="success"
    />

    <div class="title">月收入</div>
    <div class="tip">同比上月减少</div>
    <el-progress
      class="progress"
      :text-inside="true"
      :stroke-width="24"
      :percentage="28"
      status="exception"
    />
  </div>
</template>

<script setup>
</script>

<style lang="scss">
.home-progress {
  height: 400px;
  padding: 20px;
  background: #ffffff;

  .title {
    margin-top: 10px;
    color: #666666;
    font-size: 20px;
    font-weight: 700;
  }

  .tip {
    margin-top: 10px;
    color: #888888;
    font-size: 16px;
  }

  .progress {
    margin-top: 10px;
  }
}
</style>
