<template>
  <div class="add-edit-block">
    <div class="article-form-header">
      <div>
        <p class="eyebrow">文章资讯</p>
        <h2>{{ pageTitle }}</h2>
      </div>
      <div class="header-actions">
        <el-button @click="back">{{ type === "info" ? "返回" : "取消" }}</el-button>
        <el-button
          v-if="type !== 'info'"
          type="primary"
          :loading="submitting"
          @click="onSubmit"
        >
          保存文章
        </el-button>
      </div>
    </div>

    <el-form
      ref="ruleFormRef"
      class="detail-form-content"
      :model="ruleForm"
      :rules="rules"
      label-width="90px"
    >
      <div class="form-grid">
        <section class="form-panel form-panel-main">
          <div class="section-heading">
            <h3>基本信息</h3>
            <span>{{ titleCount }}/80</span>
          </div>

          <el-form-item label="标题" prop="title">
            <el-input
              v-model.trim="ruleForm.title"
              placeholder="请输入文章标题"
              :maxlength="80"
              show-word-limit
              :readonly="type === 'info' || ro.title"
              clearable
            />
          </el-form-item>

          <el-form-item label="简介" prop="introduction">
            <template v-if="type !== 'info'">
              <el-input
                v-model.trim="ruleForm.introduction"
                type="textarea"
                :rows="5"
                :maxlength="240"
                show-word-limit
                resize="none"
                placeholder="请输入文章简介，用于前台列表展示"
              />
            </template>
            <div v-else class="plain-text">{{ ruleForm.introduction || "-" }}</div>
          </el-form-item>
        </section>

        <section class="form-panel cover-panel">
          <div class="section-heading">
            <h3>封面图片</h3>
            <span>前台展示图</span>
          </div>

          <el-form-item label="图片" prop="picture" class="cover-form-item">
            <template v-if="type !== 'info' && !ro.picture">
              <file-upload
                tip="建议上传 16:9 横图，作为资讯列表与详情页封面"
                action="file/upload"
                accept="image"
                :limit="1"
                :multiple="false"
                :file-urls="ruleForm.picture || ''"
                @change="pictureUploadChange"
              />
            </template>
            <div v-else class="preview-list">
              <img
                v-for="(item, index) in previewList(ruleForm.picture)"
                :key="`${item}-${index}`"
                :src="baseUrl + item"
                alt="文章封面"
              />
              <span v-if="!previewList(ruleForm.picture).length" class="empty-preview">暂无封面</span>
            </div>
          </el-form-item>
        </section>
      </div>

      <section class="form-panel content-panel">
        <div class="section-heading">
          <h3>正文内容</h3>
          <span>{{ contentTextCount }} 字</span>
        </div>

        <el-form-item label="内容" prop="content">
          <template v-if="type !== 'info'">
            <editor v-model="ruleForm.content" class="editor" action="file/upload" />
          </template>
          <div v-else class="rich-text" v-html="ruleForm.content || '-'" />
        </el-form-item>
      </section>
    </el-form>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from "vue";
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
const submitting = ref(false);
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
  title: [
    { required: true, message: "标题不能为空", trigger: "blur" },
    { min: 2, max: 80, message: "标题长度需在 2 到 80 个字符之间", trigger: "blur" },
  ],
  picture: [{ required: true, message: "图片不能为空", trigger: "blur" }],
  content: [
    { required: true, message: "内容不能为空", trigger: "blur" },
    { validator: validateContent, trigger: "blur" },
  ],
};

const pageTitle = computed(() => {
  if (type.value === "info") return "文章详情";
  return ruleForm.id ? "编辑文章" : "新增文章";
});
const titleCount = computed(() => String(ruleForm.title || "").length);
const contentTextCount = computed(() => getPlainText(ruleForm.content).length);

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

function normalizeForm() {
  stripBaseUrlFromFields(ruleForm, ["picture"], baseUrl);
  ruleForm.picture = previewFileList(ruleForm.picture).slice(0, 1).join(",");
  ruleForm.title = String(ruleForm.title || "").trim();
  ruleForm.introduction = String(ruleForm.introduction || "").trim();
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
  if (submitting.value) return;
  normalizeForm();
  const crossObj = storage.getObj("crossObj") || {};
  const valid = await ruleFormRef.value.validate().catch(() => false);
  if (!valid) return;

  submitting.value = true;
  try {
    await submitValidated(crossObj);
  } finally {
    submitting.value = false;
  }
}

function back() {
  emit("cancel");
}

function pictureUploadChange(fileUrls) {
  ruleForm.picture = previewFileList(fileUrls).slice(0, 1).join(",");
  ruleFormRef.value?.validateField("picture");
}

async function init(currentId, currentType) {
  id.value = currentId || "";
  type.value = currentType || "";
  submitting.value = false;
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

function getPlainText(value) {
  return String(value || "")
    .replace(/<[^>]*>/g, "")
    .replace(/&nbsp;/g, " ")
    .trim();
}

function validateContent(_rule, value, callback) {
  if (getPlainText(value).length < 5) {
    callback(new Error("内容至少输入 5 个有效字符"));
    return;
  }
  callback();
}
</script>

<style lang="scss" scoped>
.add-edit-block {
  margin: -10px;
  color: #1f2937;
}

.article-form-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  margin: 0 0 16px;
  padding: 18px 20px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: #ffffff;
}

.eyebrow {
  margin: 0 0 4px;
  color: #2563eb;
  font-size: 13px;
  font-weight: 700;
}

.article-form-header h2 {
  margin: 0;
  font-size: 22px;
  line-height: 1.3;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.detail-form-content {
  padding: 0;
  background: transparent;
}

.form-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 16px;
}

.form-panel {
  margin-bottom: 16px;
  padding: 18px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: #ffffff;
}

.section-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 18px;
  color: #64748b;
  font-size: 13px;
}

.section-heading h3 {
  margin: 0;
  color: #111827;
  font-size: 16px;
}

.cover-form-item {
  margin-bottom: 0;
}

.preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.preview-list img {
  width: 100%;
  max-width: 220px;
  aspect-ratio: 16 / 9;
  object-fit: cover;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}

.empty-preview {
  color: #94a3b8;
  font-size: 13px;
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
  width: 100%;
}

.editor :deep(.ql-container) {
  min-height: 310px;
}

.content-panel :deep(.el-form-item) {
  margin-bottom: 0;
}

.content-panel :deep(.el-form-item__content) {
  display: block;
}

@media (max-width: 900px) {
  .article-form-header,
  .header-actions {
    align-items: stretch;
    flex-direction: column;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
