<template>
  <el-submenu v-if="hasChildren" :index="String(menu.menuId)">
    <template #title>
      <span>{{ menu.name }}</span>
    </template>
    <sub-menu
      v-for="item in menu.list"
      :key="item.menuId"
      :menu="item"
      :dynamic-menu-routes="dynamicMenuRoutes"
    />
  </el-submenu>

  <el-menu-item v-else :index="String(menu.menuId)" @click="gotoRouteHandle(menu)">
    <span>{{ menu.name }}</span>
  </el-menu-item>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import SubMenu from './IndexAsideSub.vue'

const props = defineProps({
  menu: {
    type: Object,
    required: true
  },
  dynamicMenuRoutes: {
    type: Array,
    required: true
  }
})

const router = useRouter()

const hasChildren = computed(() => Array.isArray(props.menu.list) && props.menu.list.length >= 1)

const gotoRouteHandle = (menu) => {
  const route = props.dynamicMenuRoutes.filter((item) => item.meta.menuId === menu.menuId)
  if (!route.length) {
    return
  }

  if (route[0].component != null) {
    router.replace({ name: route[0].name })
    return
  }

  router.push({ name: 'notFound' })
}
</script>
