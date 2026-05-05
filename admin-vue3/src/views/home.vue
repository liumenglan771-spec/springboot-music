<template>
  <div class="home-page">
    <el-card shadow="never">
      <div class="welcome">
        <h2>欢迎使用{{ projectName }}后台管理系统</h2>
        <p>请选择左侧菜单进入对应管理模块。</p>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import base from "@/utils/base";

const projectName = base.getProjectName().projectName;
</script>

<style lang="scss" scoped>
.home-page {
  min-height: 360px;
}

.welcome {
  min-height: 260px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.welcome h2 {
  margin: 0;
  color: #303133;
  font-size: 26px;
  font-weight: 500;
}

.welcome p {
  margin: 16px 0 0;
  color: #909399;
  font-size: 14px;
}
</style>
