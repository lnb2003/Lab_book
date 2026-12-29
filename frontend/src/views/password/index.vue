<template>
  <div style="width: 40%">
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>修改密码</span>
        </div>
      </template>
      <el-form
        ref="Form"
        :rules="rules"
        :model="passwordParams"
        label-width="100px"
        style="width: 80%; padding-right: 50px"
      >
        <el-form-item label="原密码" prop="oldPassword">
          <el-input
            type="password"
            placeholder="请输入原密码"
            v-model="passwordParams.oldPassword"
            show-password
          ></el-input>
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            type="password"
            placeholder="请输入新密码"
            v-model="passwordParams.newPassword"
            show-password
          ></el-input>
        </el-form-item>
        <el-form-item label="确认新密码" prop="confirmPassword">
          <el-input
            type="password"
            placeholder="请再输入一次新密码"
            v-model="passwordParams.confirmPassword"
            show-password
          ></el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="default" :loading="submitting" @click="save"
            >保存修改</el-button
          >
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reqUpdatePassword } from '@/api/user'
import { logOut } from '@/utils/auth'
import { ElMessage } from 'element-plus'
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

//收集更新密码对象
let passwordParams = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})
//控制“保存修改”按钮是否显示加载状态
const submitting = ref<boolean>(false)
//收集表单组件
const Form = ref()
//路由器实例化
const $router = useRouter()
//验证两次新密码输入是否一致
const validatePass = (rule: any, value: string, callback: any) => {
  //先判断“确认密码框”有没有填写；再判断两次密码填写的是否一致
  if (value === '') {
    callback(new Error('请确认密码'))
  } else if (value.trim() != passwordParams.newPassword.trim()) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}
//表单校验的规则
const rules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { whitespace: true, message: '密码不能全是空格', trigger: 'blur' },
    // “大于6位小于12位”严格来说是 7~11 位
    { min: 4, max: 11, message: '密码需要大于3位小于12位', trigger: 'blur' }
  ],
  // 未填写确认的密码就提示：请输入密码；两次密码不一致提示：两次输入密码不一致
  confirmPassword: [{ required: true, validator: validatePass, trigger: 'blur' }]
}

//保存修改按钮的回调
const save = async () => {
  //校验整个表单
  const valid = await Form.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    let result = await reqUpdatePassword({
      oldPassword: passwordParams.oldPassword,
      newPassword: passwordParams.newPassword
    })
    if (result.code == 200) {
      ElMessage.success('修改密码成功')
      logOut()
      await $router.push('/login')
    }
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped></style>
