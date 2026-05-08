<template>
  <header class="admin-header">
    <div class="brand-block">
      <div class="brand-mark">AMD</div>
      <div class="brand-copy">
        <strong>{{ projectName }}</strong>
        <span>{{ currentModule }}</span>
      </div>
    </div>

    <div class="header-center">
      <div class="status-chip">
        <span class="status-dot"></span>
        <span>后台运行中</span>
      </div>
      <div class="status-time">{{ nowText }}</div>
    </div>

    <div class="header-actions">
      <div class="identity-card">
        <span class="identity-role">{{ roleName }}</span>
        <strong>{{ adminName }}</strong>
      </div>
      <button class="header-btn ghost" type="button" @click="goHome">工作台</button>
      <button class="header-btn ghost" type="button" @click="goFront">前台首页</button>
      <button class="header-btn danger" type="button" @click="logout">退出登录</button>
    </div>
  </header>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";

import http from "@/utils/http";
import storage from "@/utils/storage";
import base from "@/utils/base";
import { clearAuthStorage, disableFrontGuestMode, notifyAuthChanged } from "@/utils/auth";

const router = useRouter();
const route = useRoute();
const user = ref(null);
const nowText = ref("");
let timer = null;

const project = base.getProjectName();
const titleMap = {
  home: "工作台",
  center: "个人中心",
  updatePassword: "修改密码",
  admins: "管理员管理",
  articles: "文章资讯",
  banners: "轮播图管理",
  categories: "音乐分类",
  comments: "评论管理",
  reports: "举报管理",
  songs: "音乐分享",
  users: "用户管理",
};

const projectName = computed(() => project.projectName);
const roleValue = computed(() => storage.get("role") || user.value?.role || "");
const roleName = computed(() => {
  const role = String(roleValue.value || "").toLowerCase();
  if (role === "admin" || role === "admins") return "管理员";
  if (role === "user" || role === "users") return "用户";
  return roleValue.value || "管理员";
});
const adminName = computed(() => storage.get("adminName") || user.value?.username || "管理员");
const currentModule = computed(() => titleMap[String(route.name || "")] || "后台工作区");

function updateNow() {
  nowText.value = new Date().toLocaleString("zh-CN", {
    hour12: false,
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function logout() {
  clearAuthStorage();
  notifyAuthChanged();
  router.replace({ name: "login" });
}

function goFront() {
  disableFrontGuestMode();
  notifyAuthChanged();
  router.push("/discover");
}

function goHome() {
  if (route.path === "/index" || route.name === "home") return;
  router.push("/index");
}

onMounted(async () => {
  updateNow();
  timer = window.setInterval(updateNow, 60000);

  const sessionTable = storage.get("sessionTable");
  if (!sessionTable) return;

  try {
    const { data } = await http({ url: `${sessionTable}/session`, method: "get" });
    if (data?.code === 0) {
      user.value = data.data || null;
      if (data?.data?.id != null) {
        storage.set("userid", data.data.id);
      }
    }
  } catch {
    user.value = null;
  }
});

onBeforeUnmount(() => {
  if (timer) {
    window.clearInterval(timer);
    timer = null;
  }
});
</script>

<style lang="scss" scoped>
.admin-header {
  position: sticky;
  top: 0;
  z-index: 1200;
  height: 76px;
  display: grid;
  grid-template-columns: minmax(240px, 1fr) auto minmax(360px, 1fr);
  align-items: center;
  gap: 18px;
  padding: 0 26px;
  background: rgba(255, 255, 255, 0.92);
  border-bottom: 1px solid rgba(148, 163, 184, 0.16);
  box-shadow: 0 16px 34px rgba(51, 65, 85, 0.08);
  box-sizing: border-box;
  backdrop-filter: blur(12px);
}

.brand-block,
.header-center,
.header-actions,
.identity-card {
  display: flex;
  align-items: center;
}

.brand-block {
  min-width: 0;
  gap: 12px;
}

.brand-mark {
  width: 62px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: #fff;
  background: linear-gradient(135deg, #2563eb, #14b8a6);
  font-size: 18px;
  font-weight: 700;
}

.brand-copy {
  min-width: 0;
}

.brand-copy strong,
.identity-card strong {
  display: block;
  overflow: hidden;
  color: #172a3c;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.brand-copy strong {
  font-size: 18px;
}

.brand-copy span,
.identity-role,
.status-time {
  color: #627387;
  font-size: 13px;
}

.header-center {
  justify-content: center;
  gap: 14px;
}

.status-chip {
  height: 32px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0 12px;
  border-radius: 8px;
  color: #2563eb;
  background: #eff6ff;
  font-size: 13px;
  font-weight: 600;
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 5px rgba(34, 197, 94, 0.14);
}

.header-actions {
  min-width: 0;
  justify-content: flex-end;
  gap: 10px;
}

.identity-card {
  min-width: 128px;
  max-width: 180px;
  flex-direction: column;
  align-items: flex-start;
  padding: 8px 12px;
  border-radius: 8px;
  background: #f8fafc;
}

.header-btn {
  height: 36px;
  padding: 0 14px;
  border: 1px solid transparent;
  border-radius: 8px;
  background: transparent;
  font-size: 14px;
  cursor: pointer;
}

.header-btn.ghost {
  color: #2563eb;
  border-color: rgba(37, 99, 235, 0.18);
  background: #eff6ff;
}

.header-btn.danger {
  color: #fff;
  background: #ef4444;
}

@media (max-width: 1100px) {
  .admin-header {
    height: auto;
    grid-template-columns: 1fr;
    padding: 16px;
  }

  .header-center,
  .header-actions {
    justify-content: flex-start;
    flex-wrap: wrap;
  }
}
</style>
