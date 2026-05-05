<template>
  <div>
    <el-form
      ref="ruleFormRef"
      class="detail-form-content"
      :rules="rules"
      :model="ruleForm"
      label-width="90px"
    >
      <el-form-item label="原密码" prop="password">
        <el-input v-model="ruleForm.password" show-password />
      </el-form-item>
      <el-form-item label="新密码" prop="newpassword">
        <el-input v-model="ruleForm.newpassword" show-password />
      </el-form-item>
      <el-form-item label="确认密码" prop="repassword">
        <el-input v-model="ruleForm.repassword" show-password />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="onUpdateHandler">确认修改</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import http from '@/utils/http'
import storage from '@/utils/storage'

const router = useRouter()
const ruleFormRef = ref()
const user = ref({})
const ruleForm = reactive({
  password: '',
  newpassword: '',
  repassword: ''
})

const rules = {
  password: [{ required: true, message: '原密码不能为空', trigger: 'blur' }],
  newpassword: [{ required: true, message: '新密码不能为空', trigger: 'blur' }],
  repassword: [{ required: true, message: '确认密码不能为空', trigger: 'blur' }]
}

const loadSession = async () => {
  const { data } = await http({
    url: `${storage.get('sessionTable')}/session`,
    method: 'get'
  })

  if (data && data.code === 0) {
    user.value = data.data || {}
    return
  }

  ElMessage.error(data?.msg || '加载用户信息失败')
}

const onLogout = () => {
  storage.remove('Token')
  router.replace({ name: 'login' })
}

const onUpdateHandler = async () => {
  const valid = await ruleFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  const oldPassword = user.value.mima || user.value.password || ''
  if (ruleForm.password !== oldPassword) {
    ElMessage.error('原密码错误')
    return
  }

  if (ruleForm.newpassword !== ruleForm.repassword) {
    ElMessage.error('两次密码输入不一致')
    return
  }

  const nextUser = {
    ...user.value,
    password: ruleForm.newpassword,
    mima: ruleForm.newpassword
  }

  const { data } = await http({
    url: `${storage.get('sessionTable')}/update`,
    method: 'post',
    data: nextUser
  })

  if (data && data.code === 0) {
    ElMessage.success('修改密码成功，下次登录系统生效')
    onLogout()
    return
  }

  ElMessage.error(data?.msg || '修改密码失败')
}

onMounted(() => {
  loadSession().catch(() => {
    ElMessage.error('加载用户信息失败')
  })
})
</script>

<style lang="scss" scoped>
</style>
