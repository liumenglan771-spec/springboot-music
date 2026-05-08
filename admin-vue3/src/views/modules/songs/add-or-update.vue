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
          <el-form-item label="音乐分类" prop="categories">
            <el-select
              v-if="type !== 'info'"
              v-model="ruleForm.categories"
              placeholder="请选择音乐分类"
              :disabled="ro.categories"
            >
              <el-option
                v-for="item in categoryOptions"
                :key="item"
                :label="item"
                :value="item"
              />
            </el-select>
            <el-input v-else v-model="ruleForm.categories" readonly />
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="音乐名称" prop="yinlemingcheng">
            <el-input
              v-model="ruleForm.yinlemingcheng"
              placeholder="请输入音乐名称"
              :readonly="type === 'info' || ro.yinlemingcheng"
              clearable
            />
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="区域" prop="quyu">
            <el-select
              v-if="type !== 'info'"
              v-model="ruleForm.quyu"
              placeholder="请选择区域"
              :disabled="ro.quyu"
            >
              <el-option
                v-for="item in quyuOptions"
                :key="item"
                :label="item"
                :value="item"
              />
            </el-select>
            <el-input v-else v-model="ruleForm.quyu" readonly />
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="发布时间" prop="fabushijian">
            <el-date-picker
              v-if="type !== 'info'"
              v-model="ruleForm.fabushijian"
              type="date"
              value-format="YYYY-MM-DD"
              format="YYYY 年 MM 月 DD 日"
              placeholder="请选择发布时间"
              :disabled="ro.fabushijian"
            />
            <el-input v-else v-model="ruleForm.fabushijian" readonly />
          </el-form-item>
        </el-col>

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
          <el-form-item label="用户姓名" prop="yonghuxingming">
            <el-input
              v-model="ruleForm.yonghuxingming"
              placeholder="请输入用户姓名"
              :readonly="type === 'info' || ro.yonghuxingming"
              clearable
            />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="音乐视频" prop="yinleshipin">
        <template v-if="type !== 'info' && !ro.yinleshipin">
          <file-upload
            tip="点击上传音乐视频"
            action="file/upload"
            :limit="1"
            :multiple="true"
            :file-urls="ruleForm.yinleshipin || ''"
            @change="yinleshipinUploadChange"
          />
        </template>
        <div v-else class="file-actions">
          <el-button
            v-if="ruleForm.yinleshipin"
            type="primary"
            link
            @click="download(baseUrl + ruleForm.yinleshipin)"
          >
            预览
          </el-button>
        </div>
      </el-form-item>

      <el-form-item label="视频封面" prop="shipinfengmian">
        <template v-if="type !== 'info' && !ro.shipinfengmian">
          <file-upload
            tip="点击上传视频封面"
            action="file/upload"
            :limit="3"
            :multiple="true"
            :file-urls="ruleForm.shipinfengmian || ''"
            @change="shipinfengmianUploadChange"
          />
        </template>
        <div v-else class="preview-list">
          <img
            v-for="(item, index) in previewList(ruleForm.shipinfengmian)"
            :key="`${item}-${index}`"
            :src="baseUrl + item"
            width="100"
            height="100"
          />
        </div>
      </el-form-item>

      <el-form-item label="歌词" prop="geci">
        <template v-if="type !== 'info' && !ro.geci">
          <file-upload
            tip="点击上传歌词"
            action="file/upload"
            :limit="1"
            :multiple="true"
            :file-urls="ruleForm.geci || ''"
            @change="geciUploadChange"
          />
        </template>
        <div v-else class="file-actions">
          <el-button
            v-if="ruleForm.geci"
            type="primary"
            link
            @click="download(baseUrl + ruleForm.geci)"
          >
            下载
          </el-button>
        </div>
      </el-form-item>

      <el-form-item label="简介" prop="jianjie">
        <template v-if="type !== 'info'">
          <el-input
            v-model="ruleForm.jianjie"
            type="textarea"
            :rows="5"
            placeholder="请输入简介（选填）"
          />
        </template>
        <div v-else class="plain-text">{{ ruleForm.jianjie || '-' }}</div>
      </el-form-item>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="审核状态" prop="audit_status">
            <el-select
              v-if="type !== 'info'"
              v-model="ruleForm.audit_status"
              placeholder="请选择审核状态"
              :disabled="ro.audit_status"
            >
              <el-option label="待审核" value="pending" />
              <el-option label="已通过" value="approved" />
              <el-option label="已驳回" value="rejected" />
            </el-select>
            <el-input v-else :model-value="auditStatusText(ruleForm.audit_status)" readonly />
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="原创声明" prop="original_claim">
            <el-select
              v-if="type !== 'info'"
              v-model="ruleForm.original_claim"
              placeholder="请选择原创声明"
              :disabled="ro.original_claim"
            >
              <el-option label="本人原创" value="original" />
              <el-option label="翻唱/改编" value="cover" />
              <el-option label="已获授权" value="authorized" />
              <el-option label="来源不明" value="unknown" />
            </el-select>
            <el-input v-else :model-value="originalClaimText(ruleForm.original_claim)" readonly />
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="授权类型" prop="license_type">
            <el-select
              v-if="type !== 'info'"
              v-model="ruleForm.license_type"
              placeholder="请选择授权类型"
              :disabled="ro.license_type"
            >
              <el-option label="原创自有版权" value="original" />
              <el-option label="CC 授权" value="cc" />
              <el-option label="授权使用" value="authorized" />
              <el-option label="独家授权" value="exclusive" />
              <el-option label="非独家授权" value="nonexclusive" />
            </el-select>
            <el-input v-else :model-value="licenseTypeText(ruleForm.license_type)" readonly />
          </el-form-item>
        </el-col>

        <el-col :span="12">
          <el-form-item label="授权到期" prop="license_expire_time">
            <el-date-picker
              v-if="type !== 'info'"
              v-model="ruleForm.license_expire_time"
              type="date"
              value-format="YYYY-MM-DD"
              format="YYYY 年 MM 月 DD 日"
              placeholder="长期有效可不填"
              :disabled="ro.license_expire_time"
            />
            <el-input v-else v-model="ruleForm.license_expire_time" readonly placeholder="长期有效" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="版权说明" prop="copyright_statement">
        <template v-if="type !== 'info'">
          <el-input
            v-model="ruleForm.copyright_statement"
            type="textarea"
            :rows="3"
            placeholder="请输入版权说明、授权来源或原创承诺"
            maxlength="500"
            show-word-limit
          />
        </template>
        <div v-else class="plain-text">{{ ruleForm.copyright_statement || '-' }}</div>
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
  previewFileList,
  replaceUploadPrefix,
  stripBaseUrlFromFields,
  submitModuleForm,
  handleCrossTableState
} from '@/utils/adminForm'

const emit = defineEmits(['saved', 'cancel'])

const id = ref('')
const type = ref('')
const ruleFormRef = ref()
const baseUrl = base.get().url
const categoryOptions = ref([])
const quyuOptions = ['内地', '香港', '台湾', '日韩', '欧美']

const todayDate = () => {
  const date = new Date()
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

const initialRo = () => ({
  categories: false,
  yinlemingcheng: false,
  yinleshipin: false,
  quyu: false,
  shipinfengmian: false,
  fabushijian: false,
  geci: false,
  jianjie: false,
  chuangzuobeijing: false,
  yonghuzhanghao: false,
  yonghuxingming: false,
  thumbsupnum: false,
  crazilynum: false,
  clicktime: false,
  clicknum: false,
  userid: false,
  copyright_statement: false,
  license_type: false,
  license_expire_time: false,
  audit_status: false,
  original_claim: false
})

const initialForm = () => ({
  id: '',
  categories: '',
  yinlemingcheng: '',
  yinleshipin: '',
  quyu: '',
  shipinfengmian: '',
  fabushijian: todayDate(),
  geci: '',
  jianjie: '',
  chuangzuobeijing: '',
  yonghuzhanghao: '',
  yonghuxingming: '',
  clicktime: '',
  userid: '',
  copyright_statement: '',
  license_type: 'original',
  license_expire_time: '',
  audit_status: 'approved',
  original_claim: 'original'
})

const ro = reactive(initialRo())
const ruleForm = reactive(initialForm())

const rules = {
  categories: [],
  yinlemingcheng: [],
  yinleshipin: [],
  quyu: [],
  shipinfengmian: [],
  fabushijian: [],
  geci: [],
  jianjie: [],
  chuangzuobeijing: [],
  yonghuzhanghao: [],
  yonghuxingming: [],
  thumbsupnum: [],
  crazilynum: [],
  clicktime: [],
  clicknum: [],
  userid: [],
  copyright_statement: [],
  license_type: [],
  license_expire_time: [],
  audit_status: [],
  original_claim: []
}

const loadSession = async () => {
  const { data } = await http({
    url: `${storage.get('sessionTable')}/session`,
    method: 'get'
  })
  if (data && data.code === 0) {
    const json = data.data || {}
    if (json.yonghuzhanghao) {
      ruleForm.yonghuzhanghao = json.yonghuzhanghao
      ro.yonghuzhanghao = true
    }
    if (json.yonghuxingming) {
      ruleForm.yonghuxingming = json.yonghuxingming
      ro.yonghuxingming = true
    }
    return
  }
  ElMessage.error(data?.msg || '加载会话失败')
}

const loadCategoryOptions = async () => {
  const { data } = await http({
    url: 'option/categories/categories',
    method: 'get'
  })
  if (data && data.code === 0) {
    categoryOptions.value = data.data || []
    return
  }
  ElMessage.error(data?.msg || '加载音乐分类失败')
}

const info = async (currentId) => {
  const { data } = await http({
    url: `songs/info/${currentId}`,
    method: 'get'
  })
  if (data && data.code === 0) {
    Object.assign(ruleForm, data.data || {})
    ruleForm.chuangzuobeijing = replaceUploadPrefix(ruleForm.chuangzuobeijing, '../../../springbooton398/upload')
    return
  }
  ElMessage.error(data?.msg || '加载详情失败')
}

const previewList = (value) => previewFileList(value)

const normalizeUploads = () => {
  stripBaseUrlFromFields(ruleForm, ['yinleshipin', 'shipinfengmian', 'geci'], baseUrl)
}

const download = (file) => {
  window.open(file)
}

const auditStatusText = (status) => {
  if (status === 'approved') return '已通过'
  if (status === 'rejected') return '已驳回'
  return '待审核'
}

const originalClaimText = (value) => {
  const map = {
    original: '本人原创',
    cover: '翻唱/改编',
    authorized: '已获授权',
    unknown: '来源不明'
  }
  return map[value] || map.original
}

const licenseTypeText = (value) => {
  const map = {
    original: '原创自有版权',
    cc: 'CC 授权',
    authorized: '授权使用',
    exclusive: '独家授权',
    nonexclusive: '非独家授权'
  }
  return map[value] || map.original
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
      moduleName: 'songs',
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
    moduleName: 'songs',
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
  if (!ruleForm.fabushijian) {
    ruleForm.fabushijian = todayDate()
  }
  ruleForm.chuangzuobeijing = ''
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

const yinleshipinUploadChange = (fileUrls) => {
  ruleForm.yinleshipin = fileUrls
}

const shipinfengmianUploadChange = (fileUrls) => {
  ruleForm.shipinfengmian = fileUrls
}

const geciUploadChange = (fileUrls) => {
  ruleForm.geci = fileUrls
}

const init = async (currentId, currentType) => {
  id.value = currentId || ''
  type.value = currentType || ''
  Object.assign(ruleForm, initialForm())
  Object.assign(ro, initialRo())

  if (type.value === 'info' || type.value === 'else' || type.value === 'logistics') {
    await info(id.value)
  } else if (type.value === 'cross') {
    applyStoredFields(ruleForm, ro, storage.getObj('crossObj') || {}, [
      'categories',
      'yinlemingcheng',
      'yinleshipin',
      'quyu',
      'shipinfengmian',
      'fabushijian',
      'geci',
      'jianjie',
      'chuangzuobeijing',
      'yonghuzhanghao',
      'yonghuxingming',
      'thumbsupnum',
      'crazilynum',
      'clicktime',
      'clicknum',
      'userid',
      'copyright_statement',
      'license_type',
      'license_expire_time',
      'audit_status',
      'original_claim'
    ])
  }

  await Promise.all([loadSession(), loadCategoryOptions()])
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

.file-actions {
  min-height: 32px;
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
