<template>
  <div class="login-card">
    <button v-if="showClose" class="login-close" type="button" :aria-label="T.close" @click="emit('close')">×</button>

    <div class="login-header">
      <h1 class="login-title">{{ T.title }}</h1>
      <p class="login-subtitle">{{ T.subtitle }}</p>
    </div>

    <form class="auth-form" autocomplete="off" @submit.prevent="login">
      <div class="input-wrap">
        <span class="input-icon">
          <svg-icon icon-class="user" />
        </span>
        <input
          v-model="rulesForm.username"
          class="text-input"
          type="text"
          autocomplete="off"
          spellcheck="false"
          :placeholder="T.usernamePlaceholder"
        >
      </div>

      <div class="input-wrap">
        <span class="input-icon">
          <svg-icon icon-class="password" />
        </span>
        <input
          v-model="rulesForm.password"
          class="text-input"
          type="password"
          autocomplete="new-password"
          spellcheck="false"
          :placeholder="T.passwordPlaceholder"
        >
      </div>

      <div class="role-row">
        <span class="role-label">{{ T.roleLabel }}</span>
        <label v-for="item in roles" :key="item.roleName" class="role-option">
          <input v-model="rulesForm.role" type="radio" :value="item.roleName" name="login_role">
          <span>{{ item.roleName }}</span>
        </label>
      </div>

      <button type="submit" class="login-btn">{{ T.login }}</button>
      <button type="button" class="register-btn" @click="goRegister">{{ T.register }}</button>
    </form>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";

import http from "@/utils/http";
import menu from "@/utils/menu";
import storage from "@/utils/storage";
import { disableFrontGuestMode } from "@/utils/auth";
import { restorePlayerForCurrentSession } from "@/store/playerStore";

const props = defineProps({
  redirect: {
    type: String,
    default: "",
  },
  embedded: {
    type: Boolean,
    default: false,
  },
  showClose: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["success", "register", "close"]);

const T = {
  title: "\u539f\u521b\u6b4c\u66f2\u5206\u4eab\u5e73\u53f0",
  subtitle: "\u767b\u5f55\u540e\u5373\u53ef\u6d4f\u89c8\u3001\u4e92\u52a8\u6216\u8fdb\u5165\u540e\u53f0\u7ba1\u7406",
  usernamePlaceholder: "\u8bf7\u8f93\u5165\u7528\u6237\u540d",
  passwordPlaceholder: "\u8bf7\u8f93\u5165\u5bc6\u7801",
  roleLabel: "\u767b\u5f55\u8eab\u4efd",
  login: "\u767b\u5f55",
  register: "\u6ce8\u518c\u7528\u6237",
  close: "\u5173\u95ed",
  needUsername: "\u8bf7\u8f93\u5165\u7528\u6237\u540d",
  needPassword: "\u8bf7\u8f93\u5165\u5bc6\u7801",
  needRole: "\u8bf7\u9009\u62e9\u89d2\u8272",
  roleConfigError: "\u672a\u627e\u5230\u5bf9\u5e94\u7684\u767b\u5f55\u89d2\u8272\u914d\u7f6e",
  loginFailed: "\u767b\u5f55\u5931\u8d25",
  requestFailed: "\u767b\u5f55\u8bf7\u6c42\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u540e\u7aef\u662f\u5426\u5df2\u542f\u52a8",
};

const router = useRouter();

const rulesForm = reactive({
  username: "",
  password: "",
  role: "",
});

const roles = ref([]);
const tableName = ref("");

const DEFAULT_LOGIN_ROLES = [
  { roleName: "管理员", tableName: "admins" },
  { roleName: "用户", tableName: "users" },
];

const ADMIN_ROUTE_PREFIXES = [
  "/index",
  "/center",
  "/updatePassword",
  "/admins",
  "/articles",
  "/banners",
  "/categories",
  "/comments",
  "/interactions",
  "/reports",
  "/songs",
  "/users",
];

onMounted(() => {
  roles.value = resolveLoginRoles();
  if (roles.value.length === 1) {
    rulesForm.role = roles.value[0].roleName;
  } else {
    const userRole = roles.value.find((item) => item.tableName === "users");
    if (userRole) {
      rulesForm.role = userRole.roleName;
    }
  }
});

function showError(message) {
  ElMessage.error(message);
}

function resolveLoginRoles() {
  const menuRoles = (menu.list() || [])
    .filter((item) => item && item.tableName)
    .map((item) => ({
      roleName: normalizeRoleName(item),
      tableName: item.tableName,
    }))
    .filter((item) => item.roleName && item.tableName);

  const deduped = [];
  const seen = new Set();
  [...menuRoles, ...DEFAULT_LOGIN_ROLES].forEach((item) => {
    if (!item?.tableName || seen.has(item.tableName)) {
      return;
    }
    seen.add(item.tableName);
    deduped.push(item);
  });

  return deduped;
}

function normalizeRoleName(role) {
  if (!role) {
    return "";
  }
  if (role.tableName === "admins") {
    return "管理员";
  }
  if (role.tableName === "users") {
    return "用户";
  }
  return String(role.roleName || "").trim();
}

function resolveCurrentRole() {
  return roles.value.find((item) => item.roleName === rulesForm.role) || roles.value[0] || null;
}

function matchesRoutePrefix(path, prefixes) {
  return prefixes.some((prefix) => path === prefix || path.startsWith(`${prefix}/`));
}

function resolvePostLoginPath(sessionTable, redirect) {
  const target = typeof redirect === "string" ? redirect.trim() : "";
  if (!target || target === "/login" || target === "/register") {
    return sessionTable === "users" ? "/creator" : "/index/";
  }

  const isAdminTarget = matchesRoutePrefix(target, ADMIN_ROUTE_PREFIXES);
  if (sessionTable === "users") {
    return isAdminTarget ? "/creator" : target;
  }

  return isAdminTarget ? target : "/index/";
}

function goRegister() {
  storage.set("loginTable", "users");
  emit("register");
  if (!props.embedded) {
    router.push({ path: "/register" });
  }
}

function submitLoginRequest(url) {
  return http({
    url,
    method: "post",
    data: {
      username: rulesForm.username,
      password: rulesForm.password,
    },
  }).catch(() => {
    const params = new URLSearchParams();
    params.set("username", rulesForm.username);
    params.set("password", rulesForm.password);
    return http({
      url,
      method: "post",
      data: params,
      headers: {
        "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
      },
    });
  });
}

function login() {
  if (!rulesForm.username) {
    showError(T.needUsername);
    return;
  }
  if (!rulesForm.password) {
    showError(T.needPassword);
    return;
  }
  if (!rulesForm.role && roles.value.length > 1) {
    showError(T.needRole);
    return;
  }

  const currentRole = resolveCurrentRole();
  tableName.value = currentRole ? currentRole.tableName : "";
  rulesForm.role = currentRole ? currentRole.roleName : "";

  if (!tableName.value) {
    showError(T.roleConfigError);
    return;
  }

  submitLoginRequest(`${tableName.value}/login`)
    .then(({ data }) => {
      if (data && data.code === 0) {
        const actualTableName = data.tableName || tableName.value;
        storage.set("Token", data.token);
        storage.set("role", currentRole.roleName || rulesForm.role);
        storage.set("sessionTable", actualTableName);
        storage.set("adminName", rulesForm.username);
        if (data.userId != null) {
          storage.set("userid", data.userId);
        }
        disableFrontGuestMode();
        restorePlayerForCurrentSession();
        window.dispatchEvent(new Event("auth-changed"));
        const redirect = props.redirect || router.currentRoute.value.query.redirect;
        const path = resolvePostLoginPath(actualTableName, redirect);
        emit("success", { path, sessionTable: actualTableName });
        if (!props.embedded) {
          router.replace({ path });
        }
        return;
      }
      showError(data.msg || T.loginFailed);
    })
    .catch(() => {
      showError(T.requestFailed);
    });
}
</script>

<style lang="scss" scoped>
.login-card {
  position: relative;
  z-index: 1;
  width: 420px;
  padding: 36px 32px 30px;
  box-sizing: border-box;
  border-radius: 20px;
  background: rgba(17, 25, 40, 0.58);
  border: 1px solid rgba(255, 255, 255, 0.12);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.28);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
}

.login-close {
  position: absolute;
  top: 14px;
  right: 14px;
  width: 34px;
  height: 34px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.12);
  font-size: 24px;
  line-height: 30px;
  cursor: pointer;
}

.login-header {
  margin-bottom: 28px;
  text-align: center;
}

.login-title {
  margin: 0;
  color: #ffffff;
  font-size: 32px;
  font-weight: 700;
  letter-spacing: 1px;
}

.login-subtitle {
  margin: 10px 0 0;
  color: rgba(255, 255, 255, 0.72);
  font-size: 14px;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.input-wrap {
  position: relative;
}

.input-icon {
  position: absolute;
  top: 50%;
  left: 16px;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #8fa3bf;
  font-size: 18px;
  transform: translateY(-50%);
  pointer-events: none;
}

.text-input {
  width: 100%;
  height: 52px;
  padding: 0 16px 0 48px;
  box-sizing: border-box;
  color: #1f2937;
  font-size: 15px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 12px;
  outline: none;
  background: rgba(255, 255, 255, 0.92);
  transition: all 0.2s ease;
}

.text-input:focus {
  border-color: rgba(59, 130, 246, 0.9);
  box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.14);
  background: #ffffff;
}

.text-input::placeholder {
  color: #9aa4b2;
}

.role-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  padding: 2px 2px 0;
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
}

.role-label {
  margin-right: 6px;
  font-weight: 600;
}

.role-option {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 2px 0;
  color: rgba(255, 255, 255, 0.78);
  cursor: pointer;
  user-select: none;
  transition: color 0.2s ease;
}

.role-option input {
  width: 16px;
  height: 16px;
  margin: 0;
  cursor: pointer;
  accent-color: #3b82f6;
}

.role-option span {
  transition: color 0.2s ease, font-weight 0.2s ease;
}

.role-option:hover {
  color: #ffffff;
}

.role-option:has(input:checked) {
  color: #ffffff;
}

.role-option:has(input:checked) span {
  font-weight: 600;
}

.login-btn,
.register-btn {
  width: 100%;
  height: 52px;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 1px;
  transition: all 0.2s ease;
}

.login-btn {
  margin-top: 6px;
  color: #fff;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  box-shadow: 0 12px 24px rgba(37, 99, 235, 0.28);
}

.register-btn {
  color: #fff;
  background: rgba(255, 255, 255, 0.12);
}

.login-btn:hover,
.register-btn:hover,
.login-close:hover {
  transform: translateY(-1px);
}

@media (max-width: 520px) {
  .login-card {
    width: 100%;
    padding: 28px 20px 24px;
    border-radius: 16px;
  }

  .login-title {
    font-size: 28px;
  }
}
</style>
