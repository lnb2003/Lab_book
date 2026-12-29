<template>
  <div
    class="container"
    style="height: 100vh; display: flex; justify-content: center; align-items: center"
  >
    <div
      style="
        width: 380px;
        border-radius: 8px;
        box-shadow: 0 8px 12px rgba(0, 0, 0, 0.1);
        padding: 30px;
        text-align: center;
        background-color: white;
      "
    >
      <div style="text-align: left">
        <el-button @click="back" size="small" icon="Back" text> 返回 </el-button>
      </div>

      <div style="margin-top: 10px; margin-bottom: 20px; font-weight: 800; font-size: 20px">
        欢迎注册智能实验室预约系统
      </div>

      <el-form
        ref="Form"
        :model="userRegisterParams"
        :rules="rules"
        @submit.prevent="register"
        label-width="0px"
        style="width: 100%"
      >
        <el-form-item prop="username">
          <el-input
            v-model="userRegisterParams.username"
            size="large"
            placeholder="请输入账号"
            prefix-icon="User"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="userRegisterParams.password"
            size="large"
            placeholder="请输入密码"
            prefix-icon="Lock"
            type="password"
            show-password
          />
        </el-form-item>

        <el-form-item prop="confirmPassword">
          <el-input
            v-model="userRegisterParams.confirmPassword"
            size="large"
            placeholder="请重新输入密码"
            prefix-icon="Lock"
            type="password"
            show-password
          />
        </el-form-item>
      </el-form>

      <el-button
        @click="register"
        type="primary"
        size="default"
        style="width: 100%"
        :loading="loading"
        :disabled="loading"
      >
        注册
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import { ref, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { reqRegister } from '@/api/auth'

// 获取路由器实例
const $router = useRouter()

// 获取表单实例，用于调用校验方法
const Form = ref<FormInstance>()

// 控制按钮加载状态，同时防止重复提交
const loading = ref(false)

// 收集用户的注册信息
const userRegisterParams = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

// 表单校验规则
const rules: FormRules<typeof userRegisterParams> = {
  username: [
    {
      required: true,
      message: '请输入账号',
      trigger: 'blur'
    },
    {
      whitespace: true,
      message: '用户名不能全是空格',
      trigger: 'blur'
    },
    {
      min: 3,
      max: 5,
      message: '用户名需要大于2位小于6位',
      trigger: 'blur'
    }
  ],
  password: [
    {
      required: true,
      message: '请输入密码',
      trigger: 'blur'
    },
    {
      whitespace: true,
      message: '密码不能全是空格',
      trigger: 'blur'
    },
    {
      min: 7,
      max: 11,
      message: '密码需要大于6位小于12位',
      trigger: 'blur'
    }
  ],
  confirmPassword: [
    {
      required: true,
      trigger: 'blur',
      validator: (_rule, value, callback) => {
        if (!value) {
          callback(new Error('请重新输入密码'))
        } else if (value !== userRegisterParams.password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      }
    }
  ]
}

// 如果confirmPassword不为空，然后用户又去修改了password，那么confirmPassword之前的校验结果就需要舍弃，需要重新校验一次
watch(
  () => userRegisterParams.password,
  () => {
    if (userRegisterParams.confirmPassword) {
      // 校验失败时，提示会显示在输入框下方
      Form.value?.validateField('confirmPassword').catch(() => {})
    }
  }
)

// 注册按钮的回调
const register = async () => {
  if (loading.value || !Form.value) return
  // 提交前校验整个表单，失败时停止提交
  const valid = await Form.value.validate().catch(() => false)
  if (!valid) return
  //注册按钮开始加载
  loading.value = true
  //发送请求注册
  try {
    let result = await reqRegister(userRegisterParams)
    if (result.code == 200) {
      ElMessage.success('注册成功，请登录')
      await $router.push('/login')
    }
  } finally {
    // 无论校验是否通过、处理是否成功，都恢复按钮状态
    loading.value = false
  }
}

// 返回登录页面
const back = () => {
  $router.push('/login')
}
</script>

<style scoped></style>
