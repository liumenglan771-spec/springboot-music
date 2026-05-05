<template>
  <el-aside class="index-aside" width="200px">
    <div class="index-aside-inner">
      <el-menu default-active="1">
        <el-menu-item index="1" @click="menuHandler('/')">
          首页
        </el-menu-item>
        <sub-menu
          v-for="menu in menuList"
          :key="menu.menuId"
          :menu="menu"
          :dynamic-menu-routes="dynamicMenuRoutes"
        />
      </el-menu>
    </div>
  </el-aside>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import SubMenu from '@/components/index/IndexAsideSub.vue'

const router = useRouter()
const menuList = ref([])
const dynamicMenuRoutes = ref([])

const menuHandler = (path) => {
  router.push({ path })
}

onMounted(() => {
  menuList.value = JSON.parse(sessionStorage.getItem('menuList') || '[]')
  dynamicMenuRoutes.value = JSON.parse(sessionStorage.getItem('dynamicMenuRoutes') || '[]')
})
</script>

<style lang="scss" scoped>
.index-aside {
  margin-top: 80px;
  overflow: hidden;

  .index-aside-inner {
    width: 217px;
    height: 100%;
    overflow-y: scroll;
  }
}
</style>
