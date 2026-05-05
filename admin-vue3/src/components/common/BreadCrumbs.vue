<template>
  <el-breadcrumb class="app-breadcrumb" separator="/">
    <el-breadcrumb-item v-for="item in levelList" :key="item.path">
      <span v-if="item.isCurrent">{{ item.title }}</span>
      <a v-else @click.prevent="handleLink(item)">{{ item.title }}</a>
    </el-breadcrumb-item>
  </el-breadcrumb>
</template>

<script setup>
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const titleMap = {
  home: "首页",
  center: "个人中心",
  updatePassword: "修改密码",
  login: "登录",
  register: "注册",
  admins: "管理员管理",
  articles: "文章管理",
  banners: "轮播图管理",
  categories: "音乐分类管理",
  comments: "评论管理",
  interactions: "收藏管理",
  reports: "举报管理",
  songs: "音乐管理",
  users: "用户管理",
};

function resolveTitle(record) {
  const metaTitle = String(record.meta?.title || "");
  return titleMap[String(record.name || "")] || titleMap[metaTitle] || metaTitle || "";
}

const levelList = computed(() => {
  const matched = route.matched
    .filter((record) => record.name && record.name !== "notFound")
    .map((record, index, list) => ({
      path: record.path,
      redirect: record.redirect,
      title: resolveTitle(record),
      isCurrent: index === list.length - 1,
    }))
    .filter((item) => item.title);

  if (!matched.length || matched[0].path === "/index") {
    return matched;
  }

  return [
    { path: "/index", title: "首页", isCurrent: false },
    ...matched.map((item, index, list) => ({
      ...item,
      isCurrent: index === list.length - 1,
    })),
  ];
});

function handleLink(item) {
  if (item.redirect && item.redirect !== "noRedirect") {
    router.push(item.redirect);
    return;
  }
  router.push(item.path);
}
</script>

<style lang="scss" scoped>
.app-breadcrumb {
  min-height: 40px;
  display: flex;
  align-items: center;
  padding: 0 12px;
  background: #fff;
  border: 1px solid #ebeef5;
  box-sizing: border-box;
}

.app-breadcrumb a {
  color: #606266;
  cursor: pointer;
}

.app-breadcrumb a:hover {
  color: #409eff;
}
</style>
