<template>
  <div
    style="height: 100vh; display: flex; justify-content: center; align-items: center"
    class="container"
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
      <div style="margin-top: 10px; margin-bottom: 20px; font-weight: 800; font-size: 20px">
        基于Agent智能预约系统
      </div>
      <el-form ref="Form" :model="userParams" :rules="rules" label-width="0px" style="width: 100%">
        <el-form-item prop="username">
          <el-input
            size="large"
            placeholder="请输入账号"
            v-model="userParams.username"
            prefix-icon="User"
          ></el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            size="large"
            placeholder="请输入密码"
            v-model="userParams.password"
            prefix-icon="Lock"
            type="password"
            :show-password="true"
          ></el-input>
        </el-form-item>
      </el-form>
      <el-button @click="login" type="primary" size="default" style="width: 100%" :loading="loading"
        >登录</el-button
      >
      <div style="text-align: right; margin-top: 20px">
        还没有账号？请<router-link style="color: var(--el-color-primary)" to="/register"
          >注册</router-link
        >
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ElMessage } from 'element-plus'
import type { FormRules } from 'element-plus'
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { reqLogin } from '@/api/auth'
import { useUser } from '@/utils/user'
import type { LoginResponseData } from '@/api/auth/type'

//控制是否显示加载状态
let loading = ref<boolean>(false)
//获取路由器实例
let $router = useRouter()
//收集用户的账号密码信息
const userParams = reactive({
  username: '',
  password: ''
})
//解构得到浏览器本地存储token和userInfo的方法
const { saveLoginData } = useUser()
//存储表单组件的响应式对象
const Form = ref()

//登录按钮的回调
const login = async () => {
  //如果还没有拿到表单元素或者按钮处于加载状态就返回
  if (!Form.value || loading.value) return
  //登录按钮加载状态显示
  loading.value = true
  try {
    //先进行表单校验
    const valid = await Form.value.validate().catch(() => false)
    if (!valid) return
    //发送请求获取响应结果
    let result: LoginResponseData = await reqLogin(userParams)
    if (result.code == 200) {
      //在localStorage保存token和用户信息
      saveLoginData(result.data)
      //登录成功的信息提示
      ElMessage.success('登录成功！')
      //登录成功路由跳转到首页
      await $router.push('/')
    }
  } finally {
    //登录按钮加载状态取消显示
    loading.value = false
  }
}

//表单校验的规则
const rules = reactive<FormRules>({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { whitespace: true, message: '用户名不能全是空格', trigger: 'blur' },
    // “大于2位小于6位”严格来说是 3~5 位
    { min: 3, max: 5, message: '用户名需要大于2位小于6位', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { whitespace: true, message: '密码不能全是空格', trigger: 'blur' },
    // “大于6位小于12位”严格来说是 7~11 位
    { min: 4, max: 11, message: '密码需要大于3位小于12位', trigger: 'blur' }
  ]
})
</script>

<style scoped></style>
