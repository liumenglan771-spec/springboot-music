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
          <el-form-item label="收藏名称" prop="name">
            <el-input
              v-model="ruleForm.name"
              placeholder="请输入收藏名称"
              :readonly="type === 'info' || ro.name"
              clearable
            />
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="推荐类型" prop="inteltype">
            <el-input
              v-model="ruleForm.inteltype"
              placeholder="请输入推荐类型"
              :readonly="type === 'info' || ro.inteltype"
              clearable
            />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="收藏图片" prop="picture">
        <template v-if="type !== 'info' && !ro.picture">
          <file-upload
            tip="点击上传收藏图片"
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

      <el-form-item class="btn-row">
        <el-button v-if="type !== 'info'" type="primary" @click="onSubmit">提交</el-button>
        <el-button v-if="type !== 'info'" @click="back">取消</el-button>
        <el-button v-else @click="back">返回</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/utils/http'
import storage from '@/utils/storage'
import base from '@/utils/base'
import {
  applyStoredFields,
  checkCrossLimit,
  handleCrossTableState,
  previewFileList,
  stripBaseUrlFromFields,
  submitModuleForm
} from '@/utils/adminForm'

const emit = defineEmits(['saved', 'cancel'])

const id = ref('')
const type = ref('')
const ruleFormRef = ref()
const baseUrl = base.get().url

const ro = reactive({
  userid: false,
  refid: false,
  tablename: false,
  name: false,
  picture: false,
  type: false,
  inteltype: false
})

const ruleForm = reactive({
  id: '',
  userid: '',
  refid: '',
  tablename: '',
  name: '',
  picture: '',
  type: '',
  inteltype: ''
})

const initialForm = () => ({
  id: '',
  userid: '',
  refid: '',
  tablename: '',
  name: '',
  picture: '',
  type: '',
  inteltype: ''
})

const initialRo = () => ({
  userid: false,
  refid: false,
  tablename: false,
  name: false,
  picture: false,
  type: false,
  inteltype: false
})

const rules = {
  userid: [{ required: true, message: '用户ID不能为空', trigger: 'blur' }],
  refid: [],
  tablename: [],
  name: [{ required: true, message: '收藏名称不能为空', trigger: 'blur' }],
  picture: [{ required: true, message: '收藏图片不能为空', trigger: 'blur' }],
  type: [],
  inteltype: []
}

const info = async (currentId) => {
  const { data } = await http({
    url: `interactions/info/${currentId}`,
    method: 'get'
  })
  if (data && data.code === 0) {
    Object.assign(ruleForm, data.data || {})
    return
  }
  ElMessage.error(data?.msg || '加载详情失败')
}

const previewList = (value) => previewFileList(value)

const normalizeUploads = () => {
  stripBaseUrlFromFields(ruleForm, ['picture'], baseUrl)
}

const submitValidated = async (crossObj) => {
  if (type.value === 'cross') {
    const crossState = await handleCrossTableState({
      storage,
      http,
      crossObj
    })
    const canSubmit = await checkCrossLimit({
      http,
      moduleName: 'interactions',
      ruleForm,
      ...crossState
    })
    if (!canSubmit) {
      ElMessage.error(storage.get('tips'))
      return
    }
  }

  const { data } = await submitModuleForm({
    http,
    moduleName: 'interactions',
    ruleForm
  })

  if (data && data.code === 0) {
    ElMessage.success('操作成功')
    emit('saved')
    return
  }

  ElMessage.error(data?.msg || '操作失败')
}

const onSubmit = async () => {
  normalizeUploads()
  const crossObj = storage.getObj('crossObj') || {}
  const valid = await ruleFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }
  await submitValidated(crossObj)
}

const back = () => {
  emit('cancel')
}

const pictureUploadChange = (fileUrls) => {
  ruleForm.picture = fileUrls
}

const init = async (currentId, currentType) => {
  id.value = currentId || ''
  type.value = currentType || ''
  Object.assign(ruleForm, initialForm())
  Object.assign(ro, initialRo())

  if (type.value === 'info' || type.value === 'else' || type.value === 'logistics') {
    await info(id.value)
    return
  }

  if (type.value === 'cross') {
    applyStoredFields(
      ruleForm,
      ro,
      storage.getObj('crossObj') || {},
      ['userid', 'refid', 'tablename', 'name', 'picture', 'type', 'inteltype']
    )
  }
}

defineExpose({ init })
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

.btn-row :deep(.el-button) {
  min-width: 88px;
}
</style>
