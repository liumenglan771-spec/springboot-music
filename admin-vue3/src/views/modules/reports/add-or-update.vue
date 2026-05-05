<template>
  <div class="add-edit-block">
    <el-form ref="formRef" :model="ruleForm" :rules="rules" label-width="120px">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="歌曲" prop="yinlemingcheng">
            <el-input v-model="ruleForm.yinlemingcheng" :readonly="isReadonly" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="举报类型" prop="reporttype">
            <el-select v-model="ruleForm.reporttype" :disabled="isReadonly" style="width: 100%">
              <el-option label="歌曲" value="song" />
              <el-option label="评论" value="comment" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="审核状态" prop="sfsh">
            <el-select v-model="ruleForm.sfsh" :disabled="isReadonly" style="width: 100%">
              <el-option label="待审核" value="pending" />
              <el-option label="已通过" value="approved" />
              <el-option label="已驳回" value="rejected" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="发布时间" prop="fabushijian">
            <el-date-picker
              v-if="!isReadonly"
              v-model="ruleForm.fabushijian"
              type="date"
              value-format="YYYY-MM-DD"
              style="width: 100%"
            />
            <el-input v-else v-model="ruleForm.fabushijian" readonly />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="举报原因" prop="jubaoyuanyin">
        <el-input v-model="ruleForm.jubaoyuanyin" :readonly="isReadonly" />
      </el-form-item>

      <el-form-item label="对象简介" prop="shipinjianjie">
        <el-input v-model="ruleForm.shipinjianjie" type="textarea" :rows="4" :readonly="isReadonly" />
      </el-form-item>

      <el-form-item label="举报详情" prop="liyou">
        <el-input v-model="ruleForm.liyou" type="textarea" :rows="4" :readonly="isReadonly" />
      </el-form-item>

      <el-form-item label="审核回复" prop="shhf">
        <el-input v-model="ruleForm.shhf" type="textarea" :rows="4" :readonly="isReadonly" />
      </el-form-item>

      <el-form-item class="btn-row">
        <el-button v-if="!isReadonly" type="primary" @click="onSubmit">提交</el-button>
        <el-button @click="back">{{ isReadonly ? "返回" : "取消" }}</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from "vue";
import { ElMessage } from "element-plus";

import http from "@/utils/http";
import storage from "@/utils/storage";

const emit = defineEmits(["saved", "cancel"]);

const formRef = ref(null);
const id = ref("");
const type = ref("");

const isReadonly = computed(() => type.value === "info");

const initialForm = () => ({
  id: "",
  yinlemingcheng: "",
  fabushijian: "",
  shipinjianjie: "",
  yonghuzhanghao: "",
  yonghuxingming: "",
  jubaoyuanyin: "疑似违规内容",
  liyou: "",
  sfsh: "pending",
  shhf: "",
  userid: "",
  reporterid: "",
  reporttype: "song",
  songid: "",
  commentid: "",
});

const ruleForm = reactive(initialForm());

const rules = {
  jubaoyuanyin: [{ required: true, message: "举报原因不能为空", trigger: "blur" }],
  sfsh: [{ required: true, message: "审核状态不能为空", trigger: "change" }],
};

async function loadSession() {
  const sessionTable = storage.get("sessionTable");
  if (!sessionTable) return;
  const { data } = await http({ url: `${sessionTable}/session`, method: "get" });
  if (data?.code === 0 && data.data?.id) {
    ruleForm.reporterid = data.data.id;
  }
}

async function info(currentId) {
  const { data } = await http({ url: `reports/info/${currentId}`, method: "get" });
  if (data?.code === 0) {
    Object.assign(ruleForm, data.data || {});
    ruleForm.fabushijian = data.data?.reportTime || data.data?.addtime || data.data?.fabushijian || "";
    return;
  }
  ElMessage.error(data?.msg || "加载举报失败");
}

function applyCrossSong() {
  const crossObj = storage.getObj("crossObj") || {};
  Object.assign(ruleForm, {
    yinlemingcheng: crossObj.yinlemingcheng || "",
    fabushijian: crossObj.fabushijian || "",
    shipinjianjie: crossObj.jianjie || "",
    yonghuzhanghao: crossObj.yonghuzhanghao || "",
    yonghuxingming: crossObj.yonghuxingming || "",
    userid: crossObj.userid || "",
    songid: id.value || crossObj.id || "",
    reporttype: "song",
    sfsh: "pending",
  });
}

async function onSubmit() {
  const valid = await formRef.value.validate().catch(() => false);
  if (!valid) return;

  const payload = { ...ruleForm };
  const url = payload.id ? "reports/update" : "reports/save";
  const { data } = await http({ url, method: "post", data: payload });
  if (data?.code === 0) {
    ElMessage.success("保存成功");
    emit("saved");
    return;
  }
  ElMessage.error(data?.msg || "保存失败");
}

function back() {
  emit("cancel");
}

async function init(currentId, currentType) {
  id.value = currentId || "";
  type.value = currentType || "";
  Object.assign(ruleForm, initialForm());

  if (type.value === "info") {
    await info(id.value);
  } else if (type.value === "cross") {
    applyCrossSong();
  }

  await loadSession();
}

defineExpose({ init });
</script>

<style lang="scss" scoped>
.add-edit-block {
  padding: 12px;
}

.btn-row :deep(.el-button) {
  min-width: 88px;
}
</style>
