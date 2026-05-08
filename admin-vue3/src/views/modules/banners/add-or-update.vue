<template>
  <div class="add-edit-block">
    <el-form
      ref="ruleFormRef"
      class="detail-form-content"
      :model="ruleForm"
      :rules="rules"
      label-width="90px"
    >
      <el-form-item label="轮播名称" prop="name">
        <el-input
          v-model="ruleForm.name"
          placeholder="请输入轮播名称"
          :readonly="type === 'info' || ro.name"
          clearable
        />
      </el-form-item>

      <el-form-item label="轮播图" prop="value">
        <template v-if="type !== 'info' && !ro.value">
          <div class="upload-control">
            <file-upload
              tip="建议上传宽幅图片，前台首页将直接使用该图展示"
              action="file/upload"
              :limit="1"
              :multiple="false"
              accept="image"
              :file-urls="ruleForm.value || ''"
              @change="valueUploadChange"
            />
          </div>
        </template>
        <div v-else class="preview-list">
          <img
            v-for="(item, index) in previewList(ruleForm.value)"
            :key="`${item}-${index}`"
            :src="baseUrl + item"
            width="100"
            height="100"
          />
        </div>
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
  stripBaseUrlFromFields,
  submitModuleForm,
} from "@/utils/adminForm";

const emit = defineEmits(["saved", "cancel"]);

const id = ref("");
const type = ref("");
const ruleFormRef = ref();
const baseUrl = base.get().url;

const ro = reactive({
  name: false,
  value: false,
});

const ruleForm = reactive({
  id: "",
  name: "",
  value: "",
});

const rules = {
  name: [{ required: true, message: "轮播名称不能为空", trigger: "blur" }],
  value: [{ required: true, message: "请上传轮播图", trigger: "change" }],
};

async function info(currentId) {
  const { data } = await http({
    url: `banners/info/${currentId}`,
    method: "get",
  });
  if (data && data.code === 0) {
    Object.assign(ruleForm, data.data || {});
    return;
  }
  ElMessage.error(data?.msg || "加载详情失败");
}

function previewList(value) {
  return previewFileList(value);
}

function normalizeUploads() {
  stripBaseUrlFromFields(ruleForm, ["value"], baseUrl);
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
      moduleName: "banners",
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
    moduleName: "banners",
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

function valueUploadChange(fileUrls) {
  ruleForm.value = fileUrls;
  ruleFormRef.value?.validateField("value");
}

async function init(currentId, currentType) {
  id.value = currentId || "";
  type.value = currentType || "";
  Object.assign(ruleForm, { id: "", name: "", value: "" });
  Object.assign(ro, { name: false, value: false });

  if (type.value === "info" || type.value === "else" || type.value === "logistics") {
    await info(id.value);
    return;
  }

  if (type.value === "cross") {
    applyStoredFields(ruleForm, ro, storage.getObj("crossObj") || {}, ["name", "value"]);
  }
}

defineExpose({ init });
</script>

<style lang="scss" scoped>
.add-edit-block {
  margin: -10px;
}

.detail-form-content {
  max-width: 760px;
  padding: 18px 12px;
  background: transparent;
}

.upload-control {
  width: 100%;
}

.preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.preview-list img {
  width: 180px;
  height: 96px;
  border-radius: 6px;
  border: 1px solid #dce3ee;
  object-fit: cover;
  background: #f7f9fc;
}

.btn-row :deep(.el-button) {
  min-width: 88px;
}
</style>
