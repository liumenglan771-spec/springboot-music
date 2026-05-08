<template>
  <div>
    <el-upload
      :action="actionUrl"
      list-type="picture-card"
      :multiple="multiple"
      :limit="limit"
      :headers="headers"
      :file-list="fileList"
      :accept="inputAccept"
      :on-exceed="handleExceed"
      :on-preview="handleUploadPreview"
      :on-remove="handleRemove"
      :on-success="handleUploadSuccess"
      :on-error="handleUploadErr"
      :before-upload="handleBeforeUpload"
    >
      <el-icon><Plus /></el-icon>
      <template #tip>
        <div v-if="tip" class="el-upload__tip upload-tip">{{ tip }}</div>
      </template>
    </el-upload>
    <el-dialog v-model="dialogVisible" width="520px" append-to-body>
      <img width="100%" :src="dialogImageUrl" alt="预览图" />
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { ElMessage } from "element-plus";
import { Plus } from "@element-plus/icons-vue";
import storage from "@/utils/storage";
import base from "@/utils/base";

const props = defineProps({
  tip: {
    type: String,
    default: "",
  },
  action: {
    type: String,
    default: "",
  },
  limit: {
    type: Number,
    default: 1,
  },
  multiple: {
    type: Boolean,
    default: false,
  },
  fileUrls: {
    type: String,
    default: "",
  },
  accept: {
    type: String,
    default: "",
  },
});

const emit = defineEmits(["change"]);

const dialogVisible = ref(false);
const dialogImageUrl = ref("");
const fileList = ref([]);
const fileUrlList = ref([]);
const baseConfig = base.get();

const headers = computed(() => ({
  Token: storage.get("Token"),
}));

const actionUrl = computed(() => `/${baseConfig.name}/${props.action}`);
const inputAccept = computed(() => {
  if (props.accept === "image") return "image/*";
  return props.accept;
});

const normalizePublicUrl = (url) => {
  if (!url) return "";
  const cleanUrl = url.split("?")[0];
  return cleanUrl.startsWith("http") ? cleanUrl : `${baseConfig.url}${cleanUrl}`;
};

const setFileList = (nextList) => {
  const normalizedFiles = [];
  const normalizedUrls = [];

  nextList.forEach((item, index) => {
    const publicUrl = normalizePublicUrl(item.url);
    normalizedFiles.push({
      name: item.name ?? String(index),
      url: publicUrl,
    });
    normalizedUrls.push(publicUrl.replace(baseConfig.url, ""));
  });

  fileList.value = normalizedFiles;
  fileUrlList.value = normalizedUrls;
};

const init = () => {
  if (!props.fileUrls) {
    fileList.value = [];
    fileUrlList.value = [];
    return;
  }

  const rawFiles = props.fileUrls
    .split(",")
    .filter(Boolean)
    .map((url, index) => ({
      name: String(index),
      url,
    }));

  setFileList(rawFiles);
};

const handleBeforeUpload = (file) => {
  if (props.accept === "image" && !String(file.type || "").startsWith("image/")) {
    ElMessage.warning("请上传图片文件");
    return false;
  }
  return true;
};

const handleUploadSuccess = (res, file, nextList) => {
  if (res && res.code === 0) {
    nextList[nextList.length - 1].url = `upload/${file.response.file}`;
    setFileList(nextList);
    emit("change", fileUrlList.value.join(","));
    return;
  }

  ElMessage.error(res?.msg || "文件上传失败");
};

const handleUploadErr = () => {
  ElMessage.error("文件上传失败");
};

const handleRemove = (_file, nextList) => {
  setFileList(nextList);
  emit("change", fileUrlList.value.join(","));
};

const handleUploadPreview = (file) => {
  dialogImageUrl.value = file.url;
  dialogVisible.value = true;
};

const handleExceed = () => {
  ElMessage.warning(`最多上传 ${props.limit} 个文件`);
};

watch(
  () => props.fileUrls,
  () => {
    init();
  },
  { immediate: true },
);
</script>

<style lang="scss" scoped>
.upload-tip {
  color: #64748b;
  line-height: 1.6;
}
</style>
