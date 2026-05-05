<template>
  <div class="add-edit-block">
    <el-form
      ref="ruleFormRef"
      class="detail-form-content"
      :model="ruleForm"
      :rules="rules"
      label-width="90px"
    >
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="用户名" prop="username">
            <el-input
              v-model="ruleForm.username"
              placeholder="请输入用户名"
              :readonly="type === 'info' || ro.username"
              clearable
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="ruleForm.password"
              placeholder="请输入密码"
              :readonly="type === 'info' || ro.password"
              clearable
              show-password
            />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item class="btn-row">
        <el-button v-if="type !== 'info'" type="primary" @click="onSubmit">提交</el-button>
        <el-button v-if="type !== 'info'" @click="back">取消</el-button>
        <el-button v-else @click="back">返回</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { ElMessage } from "element-plus";

import http from "@/utils/http";
import storage from "@/utils/storage";
import { applyStoredFields, checkCrossLimit, handleCrossTableState, submitModuleForm } from "@/utils/adminForm";

const emit = defineEmits(["saved", "cancel"]);

const ruleFormRef = ref(null);
const id = ref("");
const type = ref("");

const ro = reactive({
  username: false,
  password: false,
  role: false,
});

const ruleForm = reactive({
  username: "",
  password: "",
  role: "",
});

const rules = {
  username: [{ required: true, message: "用户名不能为空", trigger: "blur" }],
  password: [{ required: true, message: "密码不能为空", trigger: "blur" }],
  role: [],
};

function assignRuleForm(data = {}) {
  Object.assign(ruleForm, {
    id: data.id || "",
    username: data.username || "",
    password: data.password || "",
    role: data.role || "",
    crossuserid: data.crossuserid || "",
    crossrefid: data.crossrefid || "",
  });
}

function resetReadonly() {
  Object.keys(ro).forEach((key) => {
    ro[key] = false;
  });
}

async function info(recordId) {
  const { data } = await http({
    url: `admins/info/${recordId}`,
    method: "get",
  });
  if (data && data.code === 0) {
    assignRuleForm(data.data || {});
  } else {
    ElMessage.error(data.msg);
  }
}

async function init(recordId, recordType) {
  id.value = recordId || "";
  type.value = recordType || "";
  resetReadonly();
  assignRuleForm({});

  if (type.value === "info" || type.value === "else" || type.value === "logistics") {
    await info(id.value);
  } else if (type.value === "cross") {
    applyStoredFields(ruleForm, ro, storage.getObj("crossObj") || {}, [
      "username",
      "password",
      "role",
    ]);
  }
}

async function submitValidated(crossObj) {
  if (type.value === "cross") {
    const crossState = await handleCrossTableState({
      storage,
      http,
      crossObj,
    });
    const canSubmit = await checkCrossLimit({
      http,
      moduleName: "admins",
      ruleForm,
      ...crossState,
    });
    if (!canSubmit) {
      ElMessage.error(storage.get("tips"));
      return;
    }
  }

  const { data } = await submitModuleForm({
    http,
    moduleName: "admins",
    ruleForm,
  });

  if (data && data.code === 0) {
    ElMessage({
      message: "操作成功",
      type: "success",
      duration: 1500,
      onClose: () => emit("saved"),
    });
  } else {
    ElMessage.error(data.msg);
  }
}

function onSubmit() {
  const crossObj = storage.getObj("crossObj") || {};
  ruleFormRef.value?.validate(async (valid) => {
    if (!valid) return;
    await submitValidated(crossObj);
  });
}

function back() {
  emit("cancel");
}

defineExpose({ init });
</script>

<style lang="scss" scoped>
.add-edit-block {
  margin: -10px;
}

.detail-form-content {
  padding: 12px;
  background: transparent;
}

.btn-row :deep(.el-button) {
  min-width: 88px;
}
</style>
