<template>
  <div class="add-edit-block">
    <el-form
      ref="ruleFormRef"
      class="detail-form-content"
      :model="ruleForm"
      :rules="rules"
      label-width="90px"
    >
      <el-form-item label="标题" prop="title">
        <el-input
          v-model="ruleForm.title"
          placeholder="请输入标题"
          :readonly="type === 'info' || ro.title"
          clearable
        />
      </el-form-item>

      <el-form-item label="图片" prop="picture">
        <template v-if="type !== 'info' && !ro.picture">
          <file-upload
            tip="点击上传图片"
            action="file/upload"
            :limit="3"
            :multiple="true"
            :file-urls="ruleForm.picture || ''"
            @change="pictureUploadChange"
          />
        </template>
        <div v-else class="preview-list">
          <img
            v-for="(item, index) in previewList(ruleForm.picture)"
            :key="`${item}-${index}`"
            :src="baseUrl + item"
            width="100"
            height="100"
          />
        </div>
      </el-form-item>

      <el-form-item label="简介" prop="introduction">
        <template v-if="type !== 'info'">
          <el-input
            v-model="ruleForm.introduction"
            type="textarea"
            :rows="5"
            placeholder="请输入简介"
          />
        </template>
        <div v-else class="plain-text">{{ ruleForm.introduction || "-" }}</div>
      </el-form-item>

      <el-form-item label="内容" prop="content">
        <template v-if="type !== 'info'">
          <editor v-model="ruleForm.content" class="editor" action="file/upload" />
        </template>
        <div v-else class="rich-text" v-html="ruleForm.content || '-'" />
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
import base from "@/utils/base";
import {
  applyStoredFields,
  checkCrossLimit,
  handleCrossTableState,
  previewFileList,
  replaceUploadPrefix,
  stripBaseUrlFromFields,
  submitModuleForm,
} from "@/utils/adminForm";

const emit = defineEmits(["saved", "cancel"]);

const id = ref("");
const type = ref("");
const ruleFormRef = ref();
const baseUrl = base.get().url;

const initialRo = () => ({
  title: false,
  introduction: false,
  picture: false,
  content: false,
});

const initialForm = () => ({
  id: "",
  title: "",
  introduction: "",
  picture: "",
  content: "",
});

const ro = reactive(initialRo());
const ruleForm = reactive(initialForm());

const rules = {
  title: [{ required: true, message: "标题不能为空", trigger: "blur" }],
  picture: [{ required: true, message: "图片不能为空", trigger: "blur" }],
  content: [{ required: true, message: "内容不能为空", trigger: "blur" }],
};

async function info(currentId) {
  const { data } = await http({
    url: `articles/info/${currentId}`,
    method: "get",
  });
  if (data && data.code === 0) {
    Object.assign(ruleForm, data.data || {});
    ruleForm.content = replaceUploadPrefix(ruleForm.content, "../../../springbooton398/upload");
    return;
  }
  ElMessage.error(data?.msg || "加载详情失败");
}

function previewList(value) {
  return previewFileList(value);
}

function normalizeUploads() {
  stripBaseUrlFromFields(ruleForm, ["picture"], baseUrl);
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
      moduleName: "articles",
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
    moduleName: "articles",
    ruleForm,
  });

  if (data && data.code === 0) {
    ElMessage.success("操作成功");
    emit("saved");
    return;
  }

  ElMessage.error(data?.msg || "操作失败");
}

async function onSubmit() {
  normalizeUploads();
  const crossObj = storage.getObj("crossObj") || {};
  const valid = await ruleFormRef.value.validate().catch(() => false);
  if (!valid) return;
  await submitValidated(crossObj);
}

function back() {
  emit("cancel");
}

function pictureUploadChange(fileUrls) {
  ruleForm.picture = fileUrls;
}

async function init(currentId, currentType) {
  id.value = currentId || "";
  type.value = currentType || "";
  Object.assign(ruleForm, initialForm());
  Object.assign(ro, initialRo());

  if (type.value === "info" || type.value === "else" || type.value === "logistics") {
    await info(id.value);
    return;
  }

  if (type.value === "cross") {
    applyStoredFields(ruleForm, ro, storage.getObj("crossObj") || {}, [
      "title",
      "introduction",
      "picture",
      "content",
    ]);
  }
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

.preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.plain-text {
  min-height: 32px;
  color: #606266;
  line-height: 1.6;
  white-space: pre-wrap;
}

.rich-text :deep(img) {
  max-width: 100%;
}

.editor {
  min-height: 500px;
}

.editor :deep(.ql-container) {
  min-height: 310px;
}

.btn-row :deep(.el-button) {
  min-width: 88px;
}
</style>
