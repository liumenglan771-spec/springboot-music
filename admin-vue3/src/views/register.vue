<template>
  <div class="register-page">
    <div class="register-card">
      <div class="register-header">
        <h1 class="register-title">{{ T.title }}</h1>
        <p class="register-subtitle">{{ T.subtitle }}</p>
      </div>

      <el-form ref="formRef" :model="ruleForm" :rules="rules" class="register-form" label-position="top">
        <el-form-item v-if="tableName === 'users'" :label="T.account" prop="yonghuzhanghao">
          <el-input v-model="ruleForm.yonghuzhanghao" autocomplete="off" :placeholder="T.accountPlaceholder" />
        </el-form-item>

        <el-form-item v-if="tableName === 'users'" :label="T.password" prop="mima">
          <el-input v-model="ruleForm.mima" type="password" show-password autocomplete="new-password" :placeholder="T.passwordPlaceholder" />
        </el-form-item>

        <el-form-item v-if="tableName === 'users'" :label="T.confirmPassword" prop="mima2">
          <el-input v-model="ruleForm.mima2" type="password" show-password autocomplete="new-password" :placeholder="T.confirmPasswordPlaceholder" />
        </el-form-item>

        <el-form-item v-if="tableName === 'users'" :label="T.nickname" prop="yonghuxingming">
          <el-input v-model="ruleForm.yonghuxingming" autocomplete="off" :placeholder="T.nicknamePlaceholder" />
        </el-form-item>

        <el-form-item v-if="tableName === 'users'" :label="T.age" prop="nianling">
          <el-input v-model="ruleForm.nianling" autocomplete="off" :placeholder="T.agePlaceholder" />
        </el-form-item>

        <el-form-item v-if="tableName === 'users'" :label="T.phone" prop="lianxidianhua">
          <el-input v-model="ruleForm.lianxidianhua" autocomplete="off" :placeholder="T.phonePlaceholder" />
        </el-form-item>

        <div class="form-actions">
          <el-button type="primary" class="primary-btn" @click="register">{{ T.register }}</el-button>
          <el-button class="secondary-btn" @click="goBack">{{ T.backLogin }}</el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage } from "element-plus";

import http from "@/utils/http";
import storage from "@/utils/storage";
import { isIntNumer, isMobile } from "@/utils/validate";

const T = {
  title: "\u539f\u521b\u6b4c\u66f2\u5206\u4eab\u5e73\u53f0\u6ce8\u518c",
  subtitle: "\u586b\u5199\u7528\u6237\u4fe1\u606f\u540e\u5373\u53ef\u6ce8\u518c\u524d\u53f0\u8d26\u53f7",
  account: "\u7528\u6237\u8d26\u53f7",
  password: "\u5bc6\u7801",
  confirmPassword: "\u786e\u8ba4\u5bc6\u7801",
  nickname: "\u7528\u6237\u59d3\u540d",
  age: "\u5e74\u9f84",
  phone: "\u8054\u7cfb\u7535\u8bdd",
  accountPlaceholder: "\u8bf7\u8f93\u5165\u7528\u6237\u8d26\u53f7",
  passwordPlaceholder: "\u8bf7\u8f93\u5165\u5bc6\u7801",
  confirmPasswordPlaceholder: "\u8bf7\u518d\u6b21\u8f93\u5165\u5bc6\u7801",
  nicknamePlaceholder: "\u8bf7\u8f93\u5165\u7528\u6237\u59d3\u540d",
  agePlaceholder: "\u8bf7\u8f93\u5165\u5e74\u9f84",
  phonePlaceholder: "\u8bf7\u8f93\u5165\u8054\u7cfb\u7535\u8bdd",
  register: "\u6ce8\u518c",
  backLogin: "\u8fd4\u56de\u767b\u5f55",
  repeatPasswordRequired: "\u8bf7\u518d\u6b21\u8f93\u5165\u5bc6\u7801",
  repeatPasswordMismatch: "\u4e24\u6b21\u8f93\u5165\u7684\u5bc6\u7801\u4e0d\u4e00\u81f4",
  ageMustInt: "\u5e74\u9f84\u5e94\u4e3a\u6574\u6570",
  phoneInvalid: "\u8054\u7cfb\u7535\u8bdd\u5e94\u8f93\u5165\u6b63\u786e\u7684\u624b\u673a\u53f7",
  accountRequired: "\u7528\u6237\u8d26\u53f7\u4e0d\u80fd\u4e3a\u7a7a",
  passwordRequired: "\u5bc6\u7801\u4e0d\u80fd\u4e3a\u7a7a",
  nicknameRequired: "\u7528\u6237\u59d3\u540d\u4e0d\u80fd\u4e3a\u7a7a",
  registerSuccess: "\u6ce8\u518c\u6210\u529f",
  registerFailed: "\u6ce8\u518c\u5931\u8d25",
  requestFailed: "\u6ce8\u518c\u8bf7\u6c42\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u540e\u7aef\u662f\u5426\u5df2\u542f\u52a8",
};

const router = useRouter();
const route = useRoute();
const formRef = ref(null);
const tableName = ref(storage.get("loginTable") || "users");

if (storage.get("Token")) {
  if (storage.get("sessionTable") === "users") {
    router.replace({ path: "/creator" });
  } else {
    router.replace({ path: "/index/" });
  }
}

const ruleForm = reactive({
  yonghuzhanghao: "",
  mima: "",
  mima2: "",
  yonghuxingming: "",
  nianling: "",
  lianxidianhua: "",
});

const validateConfirmPassword = (_rule, value, callback) => {
  if (!value) {
    callback(new Error(T.repeatPasswordRequired));
    return;
  }
  if (value !== ruleForm.mima) {
    callback(new Error(T.repeatPasswordMismatch));
    return;
  }
  callback();
};

const validateAge = (_rule, value, callback) => {
  if (value && !isIntNumer(value)) {
    callback(new Error(T.ageMustInt));
    return;
  }
  callback();
};

const validateMobile = (_rule, value, callback) => {
  if (value && !isMobile(value)) {
    callback(new Error(T.phoneInvalid));
    return;
  }
  callback();
};

const rules = computed(() => ({
  yonghuzhanghao: [{ required: true, message: T.accountRequired, trigger: "blur" }],
  mima: [{ required: true, message: T.passwordRequired, trigger: "blur" }],
  mima2: [{ validator: validateConfirmPassword, trigger: "blur" }],
  yonghuxingming: [{ required: true, message: T.nicknameRequired, trigger: "blur" }],
  nianling: [{ validator: validateAge, trigger: "blur" }],
  lianxidianhua: [{ validator: validateMobile, trigger: "blur" }],
}));

function resolveFrontLoginTarget() {
  const redirect = typeof route.query.redirect === "string" && route.query.redirect.startsWith("/")
    ? route.query.redirect
    : "/discover";
  const [pathWithQuery, hash = ""] = redirect.split("#");
  const [path, queryText = ""] = pathWithQuery.split("?");
  const query = Object.fromEntries(new URLSearchParams(queryText));
  query.login = "1";
  return {
    path: path || "/discover",
    query,
    hash: hash ? `#${hash}` : "",
  };
}

function goBack() {
  if (route.query.from === "front") {
    router.push(resolveFrontLoginTarget());
    return;
  }
  router.push({ path: "/login" });
}

function register() {
  formRef.value?.validate(async (valid) => {
    if (!valid) return;

    try {
      const { data } = await http({
        url: `${tableName.value}/register`,
        method: "post",
        data: {
          yonghuzhanghao: ruleForm.yonghuzhanghao,
          mima: ruleForm.mima,
          yonghuxingming: ruleForm.yonghuxingming,
          nianling: ruleForm.nianling,
          lianxidianhua: ruleForm.lianxidianhua,
        },
      });

      if (data && data.code === 0) {
        ElMessage({
          message: T.registerSuccess,
          type: "success",
          duration: 1500,
          onClose: () => {
            if (route.query.from === "front") {
              router.replace(resolveFrontLoginTarget());
              return;
            }
            router.replace({ path: "/login" });
          },
        });
        return;
      }

      ElMessage.error(data.msg || T.registerFailed);
    } catch (_error) {
      ElMessage.error(T.requestFailed);
    }
  });
}
</script>

<style lang="scss" scoped>
.register-page {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
  overflow: hidden;
  background: #f8fafc;
}

.register-page::before {
  content: "";
  position: absolute;
  inset: -18px;
  z-index: 0;
  background:
    radial-gradient(circle at top left, rgba(167, 220, 255, 0.72), transparent 36%),
    radial-gradient(circle at 80% 18%, rgba(79, 180, 255, 0.38), transparent 30%),
    linear-gradient(180deg, #dff4ff 0%, #cbeafe 42%, #eaf8ff 100%);
  filter: blur(10px);
  transform: scale(1.04);
}

.register-page::after {
  content: "";
  position: absolute;
  inset: 0;
  z-index: 1;
  background: rgba(255, 255, 255, 0.28);
}

.register-card {
  position: relative;
  z-index: 2;
  width: 460px;
  padding: 32px 28px 24px;
  border-radius: 18px;
  background: rgba(17, 25, 40, 0.62);
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 22px 60px rgba(0, 0, 0, 0.28);
  backdrop-filter: blur(14px);
}

.register-header {
  margin-bottom: 22px;
  text-align: center;
}

.register-title {
  margin: 0;
  color: #fff;
  font-size: 30px;
  font-weight: 700;
}

.register-subtitle {
  margin: 10px 0 0;
  color: rgba(255, 255, 255, 0.72);
  font-size: 14px;
}

.register-form :deep(.el-form-item__label) {
  color: rgba(255, 255, 255, 0.92);
  padding-bottom: 6px;
}

.register-form :deep(.el-input__inner) {
  height: 44px;
  border-radius: 12px;
}

.form-actions {
  display: flex;
  justify-content: center;
  gap: 14px;
  margin-top: 10px;
}

.primary-btn,
.secondary-btn {
  min-width: 110px;
  height: 42px;
  border-radius: 10px;
}

@media (max-width: 520px) {
  .register-page {
    padding: 16px;
  }

  .register-card {
    width: 100%;
    padding: 24px 18px 20px;
  }

  .form-actions {
    flex-direction: column;
  }
}
</style>
