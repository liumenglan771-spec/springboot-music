<template>
  <div class="add-edit-block">
    <el-form
      ref="ruleFormRef"
      class="detail-form-content"
      :model="ruleForm"
      :rules="rules"
      label-width="100px"
    >
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="用户账号" prop="yonghuzhanghao">
            <el-input
              v-model="ruleForm.yonghuzhanghao"
              placeholder="请输入用户账号"
              :readonly="type === 'info' || ro.yonghuzhanghao"
              clearable
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="密码" prop="mima">
            <el-input
              v-model="ruleForm.mima"
              placeholder="请输入密码"
              :readonly="type === 'info' || ro.mima"
              clearable
              show-password
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="用户姓名" prop="yonghuxingming">
            <el-input
              v-model="ruleForm.yonghuxingming"
              placeholder="请输入用户姓名"
              :readonly="type === 'info' || ro.yonghuxingming"
              clearable
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="性别" prop="xingbie">
            <el-select
              v-if="type !== 'info'"
              v-model="ruleForm.xingbie"
              placeholder="请选择性别"
              :disabled="ro.xingbie"
            >
              <el-option
                v-for="item in xingbieOptions"
                :key="item"
                :label="item"
                :value="item"
              />
            </el-select>
            <el-input v-else v-model="ruleForm.xingbie" readonly />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="年龄" prop="nianling">
            <el-input
              v-model="ruleForm.nianling"
              placeholder="请输入年龄"
              :readonly="type === 'info' || ro.nianling"
              clearable
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="联系电话" prop="lianxidianhua">
            <el-input
              v-model="ruleForm.lianxidianhua"
              placeholder="请输入联系电话"
              :readonly="type === 'info' || ro.lianxidianhua"
              clearable
            />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="头像" prop="touxiang">
        <template v-if="type !== 'info' && !ro.touxiang">
          <file-upload
            tip="点击上传头像"
            action="file/upload"
            :limit="3"
            :multiple="true"
            :file-urls="ruleForm.touxiang || ''"
            @change="touxiangUploadChange"
          />
        </template>
        <div v-else class="preview-list">
          <img
            v-for="(item, index) in previewList(ruleForm.touxiang)"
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
import { isMobile } from '@/utils/validate'

const emit = defineEmits(['saved', 'cancel'])

const id = ref('')
const type = ref('')
const ruleFormRef = ref()
const baseUrl = base.get().url
const xingbieOptions = ['男', '女']

const initialRo = () => ({
  yonghuzhanghao: false,
  mima: false,
  yonghuxingming: false,
  touxiang: false,
  xingbie: false,
  nianling: false,
  lianxidianhua: false
})

const initialForm = () => ({
  id: '',
  yonghuzhanghao: '',
  mima: '',
  yonghuxingming: '',
  touxiang: '',
  xingbie: '',
  nianling: '',
  lianxidianhua: ''
})

const ro = reactive(initialRo())
const ruleForm = reactive(initialForm())

const validateMobile = (_rule, value, callback) => {
  if (!value || isMobile(value)) {
    callback()
    return
  }
  callback(new Error('请输入正确的手机号'))
}

const rules = {
  yonghuzhanghao: [{ required: true, message: '用户账号不能为空', trigger: 'blur' }],
  mima: [{ required: true, message: '密码不能为空', trigger: 'blur' }],
  yonghuxingming: [{ required: true, message: '用户姓名不能为空', trigger: 'blur' }],
  touxiang: [],
  xingbie: [],
  nianling: [],
  lianxidianhua: [{ validator: validateMobile, trigger: 'blur' }]
}

const info = async (currentId) => {
  const { data } = await http({
    url: `users/info/${currentId}`,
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
  stripBaseUrlFromFields(ruleForm, ['touxiang'], baseUrl)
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
      moduleName: 'users',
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
    moduleName: 'users',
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

const touxiangUploadChange = (fileUrls) => {
  ruleForm.touxiang = fileUrls
}

const loadSession = async () => {
  const { data } = await http({
    url: `${storage.get('sessionTable')}/session`,
    method: 'get'
  })
  if (!(data && data.code === 0)) {
    ElMessage.error(data?.msg || '加载会话失败')
  }
}

const init = async (currentId, currentType) => {
  id.value = currentId || ''
  type.value = currentType || ''
  Object.assign(ruleForm, initialForm())
  Object.assign(ro, initialRo())

  if (type.value === 'info' || type.value === 'else' || type.value === 'logistics') {
    await info(id.value)
  } else if (type.value === 'cross') {
    applyStoredFields(
      ruleForm,
      ro,
      storage.getObj('crossObj') || {},
      ['yonghuzhanghao', 'mima', 'yonghuxingming', 'touxiang', 'xingbie', 'nianling', 'lianxidianhua']
    )
  }

  await loadSession()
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
