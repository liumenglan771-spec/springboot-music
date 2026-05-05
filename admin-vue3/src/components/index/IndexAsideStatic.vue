<template>
  <aside class="admin-nav">
    <div class="nav-sticky">
      <div class="nav-hero">
        <span class="nav-role">{{ roleName }}</span>
        <strong>{{ adminName }}</strong>
        <p>通过左侧入口管理音乐、举报、文章、用户和系统内容。</p>
      </div>

      <div v-for="section in navSections" :key="section.title" class="nav-section">
        <div class="nav-section-title">{{ section.title }}</div>
        <button
          v-for="item in section.items"
          :key="item.path"
          class="nav-link"
          :class="{ active: isActive(item.path) }"
          type="button"
          @click="go(item.path)"
        >
          <span class="nav-link-main">{{ item.label }}</span>
          <span class="nav-link-hint">{{ item.hint }}</span>
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";

import menu from "@/utils/menu";
import storage from "@/utils/storage";

const router = useRouter();
const route = useRoute();

const role = computed(() => storage.get("role") || "");
const roleName = computed(() => {
  const value = String(role.value || "").toLowerCase();
  if (value === "admin" || value === "admins") return "管理员";
  if (value === "user" || value === "users") return "用户";
  return role.value || "管理员";
});
const adminName = computed(() => storage.get("adminName") || "管理员");
const roleConfig = computed(() => {
  const menus = menu.list() || [];
  const sessionTable = storage.get("sessionTable");
  return menus.find((item) => item.tableName === sessionTable)
    || menus.find((item) => item.roleName === role.value)
    || null;
});

const fixedSections = [
  {
    title: "系统总览",
    items: [
      { path: "/index", label: "工作台", hint: "查看平台数据和待处理事项。" },
      { path: "/center", label: "个人中心", hint: "维护当前账号资料。" },
      { path: "/updatePassword", label: "修改密码", hint: "更新当前登录密码。" },
    ],
  },
];

const pathMap = {
  "/songs": "/songs",
  "/comments": "/comments",
  "/categories": "/categories",
};

const navSections = computed(() => {
  const sections = [...fixedSections];
  (roleConfig.value?.backMenu || []).forEach((group) => {
    sections.push({
      title: group.menu,
      items: (group.child || []).map((child) => ({
        path: normalizePath(`/${child.tableName}`),
        label: child.menu,
        hint: resolveHint(child.tableName),
      })),
    });
  });
  return sections;
});

function normalizePath(path) {
  return pathMap[path] || path;
}

function resolveHint(tableName) {
  return {
    admins: "管理后台管理员账号。",
    articles: "维护前台文章资讯内容。",
    banners: "管理首页轮播图片。",
    categories: "维护音乐分类标签。",
    songs: "管理音乐、封面、音频和歌词。",
    comments: "查看和处理评论内容。",
    reports: "审核用户举报和处理反馈。",
    users: "查看注册用户资料。",
    interactions: "查看收藏和点赞记录。",
  }[tableName] || "打开当前模块。";
}

function go(path) {
  router.push(normalizePath(path));
}

function isActive(path) {
  const normalized = normalizePath(path);
  if (normalized === "/index") {
    return route.path === "/index" || route.name === "home";
  }
  return route.path === normalized || route.path.startsWith(`${normalized}/`);
}
</script>

<style lang="scss" scoped>
.admin-nav {
  min-width: 0;
  padding: 18px 0 0 20px;
  box-sizing: border-box;
}

.nav-sticky {
  position: sticky;
  top: 18px;
  height: calc(100vh - 112px);
  overflow-y: auto;
  padding: 0 18px 24px 0;
  border-right: 1px solid rgba(148, 163, 184, 0.16);
  box-sizing: border-box;
}

.nav-hero {
  margin-bottom: 18px;
  padding: 18px;
  border: 1px solid rgba(37, 99, 235, 0.14);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.76);
  box-shadow: 0 16px 30px rgba(51, 65, 85, 0.08);
}

.nav-role {
  color: #2563eb;
  font-size: 13px;
  font-weight: 700;
}

.nav-hero strong {
  display: block;
  margin-top: 6px;
  color: #172a3c;
  font-size: 18px;
}

.nav-hero p {
  margin: 8px 0 0;
  color: #627387;
  font-size: 13px;
  line-height: 1.6;
}

.nav-section {
  margin-bottom: 18px;
}

.nav-section-title {
  margin: 0 0 8px 10px;
  color: #8a98a8;
  font-size: 12px;
  font-weight: 700;
}

.nav-link {
  width: 100%;
  display: block;
  margin-bottom: 8px;
  padding: 13px 14px;
  border: 1px solid transparent;
  border-radius: 8px;
  color: #243447;
  background: rgba(255, 255, 255, 0.72);
  box-shadow: 0 14px 26px rgba(51, 65, 85, 0.08);
  text-align: left;
  cursor: pointer;
}

.nav-link.active {
  border-color: rgba(37, 99, 235, 0.22);
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.12), rgba(14, 165, 233, 0.06));
  box-shadow: 0 14px 28px rgba(37, 99, 235, 0.12);
}

.nav-link-main {
  display: block;
  font-size: 15px;
  font-weight: 700;
}

.nav-link-hint {
  display: block;
  margin-top: 5px;
  color: #6b7b8d;
  font-size: 12px;
  line-height: 1.5;
}

@media (max-width: 1100px) {
  .admin-nav {
    padding: 16px 16px 0;
  }

  .nav-sticky {
    position: static;
    height: auto;
    padding: 0;
    border-right: 0;
  }
}
</style>
