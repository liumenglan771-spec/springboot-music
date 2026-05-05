<template>
  <div class="content">
    <img class="background" src="@/assets/img/404.png" alt="404" />
    <div class="text main-text">出错了，页面走丢了</div>
    <div>
      <el-button class="text" link @click="back">返回</el-button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const back = () => {
  if (window.history.length > 1) {
    router.go(-1)
    return
  }
  router.push('/')
}
</script>

<style lang="scss" scoped>
.content {
  display: flex;
  align-items: center;
  flex-direction: column;
  width: 100%;
  height: 100%;
  min-height: 900px;
  text-align: center;

  .background {
    display: inline-block;
    width: 200px;
    height: 200px;
    margin-top: 80px;
  }

  .main-text {
    margin-top: 80px;
  }

  .text {
    font-size: 24px;
    font-weight: 700;
    color: #333;
  }
}
</style>
