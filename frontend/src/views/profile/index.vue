<template>
  <div style="width: 40%">
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>个人信息</span>
        </div>
      </template>
      <el-form
        ref="Form"
        :rules="rules"
        :model="userParams"
        label-width="100px"
        style="width: 100%; padding-right: 50px"
        :v-loading="loading"
      >
        <el-form-item label="头像">
          <div style="width: 200px; height: 200px">
            <el-upload
              class="avatar-uploader"
              :http-request="handlerFileUpload"
              :show-file-list="false"
              accept="image/jpeg, image/png, image/gif, image/webp"
              :before-upload="beforeAvatarUpload"
            >
              <img v-if="userParams.avatar" :src="userParams.avatar" class="avatar" />
              <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
            </el-upload>
          </div>
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="userParams.name" :disabled="true"></el-input>
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="userParams.username" placeholder="请输入用户名"></el-input>
        </el-form-item>
        <el-form-item label="角色">
          <el-input v-model="roleLabel" :disabled="true"></el-input>
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="userParams.email" placeholder="请输入邮箱"></el-input>
        </el-form-item>
        <el-form-item label="电话号码" prop="phone">
          <el-input v-model="userParams.phone" placeholder="请输入手机号码"></el-input>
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
import { ref, reactive, onMounted, computed } from 'vue'
import { reqGetUserInfo, reqUpdateUserInfo } from '@/api/user/index'
import { useUser } from '@/utils/user'
import { ElMessage } from 'element-plus'
import type { UploadProps } from 'element-plus'
// 导入文件上传的接口
import { reqUploadFile } from '@/api/files/index'
//解构用户更新方法-在浏览器本地存储中更新当前用户信息
const { updateUser } = useUser()
//用于显示用户信息的对象
const userParams = reactive({
  name: '',
  username: '',
  role: '',
  email: '',
  phone: '',
  avatar: ''
})
//控制表单是否显示遮罩
let loading = ref<boolean>(false)
//控制“保存修改”按钮是否显示加载状态
let submitting = ref<boolean>(false)
//获取表单组件实例
const Form = ref()
//表单校验的规则
const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { whitespace: true, message: '用户名不能全是空格', trigger: 'blur' },
    // “大于2位小于6位”严格来说是 3~5 位
    { min: 3, max: 5, message: '用户名需要大于2位小于6位', trigger: 'blur' }
  ],
  email: [{ type: 'email', message: '邮箱格式错误', trigger: 'blur' }],
  phone: [{ pattern: /^1[3-9]\d{9}$/, message: '手机号格式错误', trigger: 'blur' }]
}
//获取当前登录用户信息
const getUserInfo = async () => {
  //显示表单遮罩
  loading.value = true
  try {
    let result = await reqGetUserInfo()
    if (result.code == 200) {
      Object.assign(userParams, result.data)
    }
  } finally {
    //关闭表单遮罩
    loading.value = false
  }
}

//页面挂载之后获取当前用户信息
onMounted(() => {
  getUserInfo()
})

//计算用户的角色属性
const roleLabel = computed(() => {
  return userParams.role == 'admin' ? '管理员' : userParams.role == 'student' ? '学生' : '未知角色'
})

//保存修改按钮的回调
const save = async () => {
  //验证表单校验是否通过
  const valid = await Form.value.validate().catch(() => false)
  if (!valid) return
  //“保存修改”按钮显示加载状态
  submitting.value = true
  //开启表单遮罩
  loading.value = true
  //修改浏览器本地存储的userInfo
  updateUser(userParams)
  try {
    let result = await reqUpdateUserInfo(userParams)
    if (result.code == 200) {
      ElMessage.success('修改成功')
    }
  } finally {
    //“保存修改”按钮的遮罩关闭
    submitting.value = false
    //关闭表单遮罩
    loading.value = false
  }
}

//文件上传的http请求
const handlerFileUpload = async ({ file }: any) => {
  try {
    //因为是发送网络请求，所以需要加await
    let result = await reqUploadFile(file)
    if (result.code == 200) {
      userParams.avatar = result.data?.url
    }
  } catch {}
}

//上传图片之前进行校验
const beforeAvatarUpload: UploadProps['beforeUpload'] = (rawFile) => {
  //声明可以上传的图片的格式
  const imageArr = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!imageArr.includes(rawFile.type)) {
    ElMessage.error('只能上传图片')
    return false
  }
  if (rawFile.size / 1024 / 1024 > 2) {
    ElMessage.error('上传图片的大小不能超过2MB！')
    return false
  }
  return true
}
</script>

<style scoped>
.avatar-uploader .avatar {
  width: 150px;
  height: 150px;
  display: block;
}
</style>
<style>
.avatar-uploader .el-upload {
  border: 1px dashed var(--el-border-color);
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: var(--el-transition-duration-fast);
}
.avatar-uploader .el-upload:hover {
  border-color: var(--el-color-primary);
}
.el-icon.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 178px;
  height: 178px;
  text-align: center;
}
</style>
