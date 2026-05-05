<template>
  <div class="add-edit-block">
    <el-form
      ref="ruleFormRef"
      class="detail-form-content"
      :model="ruleForm"
      :rules="rules"
      label-width="90px"
    >
      <el-form-item label="评论内容" prop="content">
        <el-input
          v-model="ruleForm.content"
          type="textarea"
          :rows="6"
          readonly
          placeholder="评论内容"
        />
      </el-form-item>

      <el-form-item label="回复内容" prop="reply">
        <el-input
          v-if="type !== 'info'"
          v-model="ruleForm.reply"
          type="textarea"
          :rows="6"
          placeholder="请输入回复内容"
        />
        <div v-else class="reply-text">{{ ruleForm.reply || "-" }}</div>
      </el-form-item>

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
  refid: false,
  userid: false,
  nickname: false,
  content: false,
  reply: false,
});

const ruleForm = reactive({
  refid: "",
  userid: "",
  nickname: "",
  content: "",
  reply: "",
});

const rules = {
  refid: [{ required: true, message: "关联记录不能为空", trigger: "blur" }],
  userid: [{ required: true, message: "用户ID不能为空", trigger: "blur" }],
  nickname: [],
  content: [{ required: true, message: "评论内容不能为空", trigger: "blur" }],
  reply: [],
};

function assignRuleForm(data = {}) {
  Object.assign(ruleForm, {
    id: data.id || "",
    refid: data.refid || "",
    userid: data.userid || "",
    nickname: data.nickname || "",
    content: data.content || "",
    reply: data.reply || "",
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
    url: `comments/info/${recordId}`,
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
      "refid",
      "userid",
      "nickname",
      "content",
      "reply",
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
      moduleName: "comments",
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
    moduleName: "comments",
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

.reply-text {
  min-height: 32px;
  color: #606266;
  line-height: 1.6;
  white-space: pre-wrap;
}

.btn-row :deep(.el-button) {
  min-width: 88px;
}
</style>
