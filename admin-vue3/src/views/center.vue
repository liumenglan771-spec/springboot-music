<template>
  <div class="profile-page">
    <section class="profile-overview">
      <div class="overview-badge">{{ profileBadge }}</div>
      <div class="overview-copy">
        <p class="overview-kicker">{{ profileRole }}</p>
        <h3>{{ profileName }}</h3>
        <p>{{ profileDescription }}</p>
      </div>
      <div class="overview-meta">
        <div class="meta-chip">
          <span>当前身份</span>
          <strong>{{ profileRole }}</strong>
        </div>
        <div class="meta-chip">
          <span>资料状态</span>
          <strong>可编辑</strong>
        </div>
      </div>
    </section>

    <section class="profile-card">
      <div class="card-head">
        <div>
          <h4>编辑资料</h4>
          <p>维护当前账号的基础信息，保存后会立即更新到系统资料中。</p>
        </div>
        <el-button type="primary" class="save-btn" @click="onUpdateHandler">保存修改</el-button>
      </div>

      <el-form
        ref="ruleFormRef"
        class="profile-form"
        :model="ruleForm"
        label-position="top"
      >
        <div v-if="flag === 'admins'" class="form-grid admin-grid">
          <el-form-item label="管理员账号" prop="username" class="field-span-2">
            <el-input
              v-model="ruleForm.username"
              placeholder="请输入管理员登录名"
              clearable
            />
          </el-form-item>
        </div>

        <div v-else class="form-grid">
          <el-form-item label="用户账号" prop="yonghuzhanghao">
            <el-input
              v-model="ruleForm.yonghuzhanghao"
              readonly
              placeholder="请输入用户账号"
              clearable
            />
          </el-form-item>

          <el-form-item label="用户姓名" prop="yonghuxingming">
            <el-input
              v-model="ruleForm.yonghuxingming"
              placeholder="请输入用户姓名"
              clearable
            />
          </el-form-item>

          <el-form-item label="性别" prop="xingbie">
            <el-select v-model="ruleForm.xingbie" placeholder="请选择性别">
              <el-option
                v-for="item in yonghuxingbieOptions"
                :key="item"
                :label="item"
                :value="item"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="年龄" prop="nianling">
            <el-input
              v-model="ruleForm.nianling"
              placeholder="请输入年龄"
              clearable
            />
          </el-form-item>

          <el-form-item label="联系电话" prop="lianxidianhua" class="field-span-2">
            <el-input
              v-model="ruleForm.lianxidianhua"
              placeholder="请输入联系电话"
              clearable
            />
          </el-form-item>

          <el-form-item label="头像" prop="touxiang" class="field-span-2">
            <file-upload
              tip="点击上传头像"
              action="file/upload"
              :limit="3"
              :multiple="true"
              :file-urls="ruleForm.touxiang || ''"
              @change="yonghutouxiangUploadChange"
            />
          </el-form-item>
        </div>
      </el-form>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import http from "@/utils/http";
import storage from "@/utils/storage";
import base from "@/utils/base";
import { isMobile } from "@/utils/validate";

const ruleFormRef = ref();
const flag = ref("");
const yonghuxingbieOptions = ["男", "女"];
const ruleForm = reactive({});

const profileRole = computed(() => (flag.value === "admins" ? "管理员" : "用户"));
const profileName = computed(() =>
  flag.value === "admins"
    ? ruleForm.username || "未设置管理员名称"
    : ruleForm.yonghuxingming || ruleForm.yonghuzhanghao || "未设置用户名称"
);
const profileBadge = computed(() => {
  const source = String(profileName.value || "").trim();
  return source ? source.slice(0, 1).toUpperCase() : "A";
});
const profileDescription = computed(() =>
  flag.value === "admins"
    ? "维护后台登录账号信息。"
    : "维护个人公开资料信息。"
);

const loadSession = async () => {
  flag.value = storage.get("sessionTable");
  const { data } = await http({
    url: `${storage.get("sessionTable")}/session`,
    method: "get",
  });

  if (data && data.code === 0) {
    Object.assign(ruleForm, data.data || {});
    return;
  }

  ElMessage.error(data?.msg || "加载个人信息失败");
};

const yonghutouxiangUploadChange = (fileUrls) => {
  ruleForm.touxiang = fileUrls;
};

const onUpdateHandler = async () => {
  if (flag.value === "users" && !ruleForm.yonghuzhanghao) {
    ElMessage.error("用户账号不能为空");
    return;
  }
  if (flag.value === "users" && !ruleForm.mima) {
    ElMessage.error("密码不能为空");
    return;
  }
  if (flag.value === "users" && !ruleForm.yonghuxingming) {
    ElMessage.error("用户姓名不能为空");
    return;
  }
  if (ruleForm.touxiang) {
    ruleForm.touxiang = ruleForm.touxiang.replace(new RegExp(base.get().url, "g"), "");
  }
  if (flag.value === "users" && ruleForm.lianxidianhua && !isMobile(ruleForm.lianxidianhua)) {
    ElMessage.error("联系电话应输入手机号格式");
    return;
  }
  if (flag.value === "admins" && !(ruleForm.username || "").trim()) {
    ElMessage.error("用户名不能为空");
    return;
  }

  const { data } = await http({
    url: `${storage.get("sessionTable")}/update`,
    method: "post",
    data: { ...ruleForm },
  });

  if (data && data.code === 0) {
    if (flag.value === "admins") {
      storage.set("adminName", ruleForm.username);
    }
    ElMessage.success("修改信息成功");
    return;
  }

  ElMessage.error(data?.msg || "修改失败");
};

onMounted(() => {
  loadSession().catch(() => {
    ElMessage.error("加载个人信息失败");
  });
});
</script>

<style lang="scss" scoped>
.profile-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.profile-overview {
  padding: 24px 26px;
  border-radius: 28px;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  gap: 20px;
  align-items: center;
  background: linear-gradient(135deg, #0f1f48, #2850c7);
  color: #f8fbff;
  box-shadow: 0 22px 40px rgba(37, 99, 235, 0.22);
}

.overview-badge {
  width: 72px;
  height: 72px;
  border-radius: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  font-weight: 800;
  background: rgba(255, 255, 255, 0.14);
  border: 1px solid rgba(255, 255, 255, 0.16);
}

.overview-kicker {
  margin: 0 0 8px;
  color: rgba(226, 232, 240, 0.82);
  font-size: 13px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.overview-copy h3 {
  margin: 0;
  font-size: 30px;
  line-height: 1.15;
  color: #ffffff;
}

.overview-copy p {
  margin: 10px 0 0;
  max-width: 560px;
  color: rgba(226, 232, 240, 0.82);
  font-size: 14px;
  line-height: 1.7;
}

.overview-meta {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.meta-chip {
  min-width: 128px;
  padding: 12px 14px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.12);
}

.meta-chip span {
  display: block;
  color: rgba(226, 232, 240, 0.74);
  font-size: 12px;
}

.meta-chip strong {
  display: block;
  margin-top: 6px;
  color: #ffffff;
  font-size: 16px;
}

.profile-card {
  padding: 26px;
  border-radius: 28px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(246, 249, 255, 0.96));
  border: 1px solid rgba(148, 163, 184, 0.16);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.6);
}

.card-head {
  margin-bottom: 22px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.card-head h4 {
  margin: 0;
  color: #13263d;
  font-size: 22px;
}

.card-head p {
  margin: 8px 0 0;
  color: #6a7a8d;
  font-size: 14px;
  line-height: 1.7;
}

.save-btn {
  min-width: 118px;
  height: 44px;
  border-radius: 14px;
}

.profile-form {
  padding: 22px;
  border-radius: 24px;
  background: #ffffff;
  border: 1px solid rgba(226, 232, 240, 0.96);
  box-shadow: 0 16px 30px rgba(15, 23, 42, 0.05);
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px 20px;
}

.admin-grid {
  grid-template-columns: minmax(0, 520px);
}

.field-span-2 {
  grid-column: span 2;
}

.profile-form :deep(.el-form-item) {
  margin-bottom: 0;
}

.profile-form :deep(.el-form-item__label) {
  padding: 0 0 8px;
  color: #486079;
  font-size: 13px;
  line-height: 1.4;
}

.profile-form :deep(.el-input__wrapper),
.profile-form :deep(.el-select__wrapper) {
  min-height: 46px;
  border-radius: 14px;
  box-shadow: 0 0 0 1px rgba(203, 213, 225, 0.8) inset;
}

.profile-form :deep(.el-input__wrapper:hover),
.profile-form :deep(.el-select__wrapper:hover) {
  box-shadow: 0 0 0 1px rgba(96, 165, 250, 0.55) inset;
}

.profile-form :deep(.el-input__wrapper.is-focus),
.profile-form :deep(.el-select__wrapper.is-focused) {
  box-shadow: 0 0 0 1px rgba(59, 130, 246, 0.92) inset;
}

.profile-form :deep(.file-preview) {
  margin-top: 10px;
}

@media (max-width: 1100px) {
  .profile-overview {
    grid-template-columns: 1fr;
  }

  .overview-meta {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .card-head {
    flex-direction: column;
    align-items: stretch;
  }

  .save-btn {
    width: 100%;
  }
}

@media (max-width: 760px) {
  .profile-overview,
  .profile-card,
  .profile-form {
    padding: 18px;
    border-radius: 22px;
  }

  .form-grid,
  .admin-grid {
    grid-template-columns: 1fr;
  }

  .field-span-2 {
    grid-column: auto;
  }

  .overview-copy h3 {
    font-size: 24px;
  }
}
</style>
