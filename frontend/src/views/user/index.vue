<template>
  <div style="width: 90%; margin: 0 auto">
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>用户管理</span>
        </div>
      </template>
      <div style="margin-bottom: 10px">
        <el-input
          placeholder="请输入用户名进行查询"
          v-model="searchParams.keywords"
          style="width: 250px; margin-right: 30px"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        ></el-input>
        <el-button
          @click="handleSearch"
          :loading="loading"
          type="primary"
          size="default"
          style="margin-right: 20px"
          icon="Search"
          >查询</el-button
        >
        <el-button @click="handleCreate" type="primary" size="default" icon="Plus"
          >添加用户</el-button
        >
      </div>
      <el-table
        border
        :data="userArr"
        style="width: 100%; margin-top: 40px"
        :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#000' }"
      >
        <el-table-column type="index" label="序号" width="80px" />
        <el-table-column align="center" prop="username" label="用户名" />
        <el-table-column align="center" prop="name" label="姓名" />
        <el-table-column align="center" prop="role" label="Role">
          <template #default="{ row }">
            {{ row.role == 'student' ? '学生' : '管理员' }}
          </template>
        </el-table-column>
        <el-table-column align="center" prop="email" label="邮箱" />
        <el-table-column align="center" prop="phone" label="电话号码" />
        <el-table-column align="center" prop="avatar" label="头像" width="80px">
          <template #default="{ row }">
            <div style="min-height: 50px">
              <img
                v-if="row.avatar"
                style="display: block; height: 50px; width: 50px; border-radius: 50%"
                :src="row.avatar"
                alt=""
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column align="center" prop="status" label="状态" width="80px">
          <template #default="{ row }">
            <el-tag :type="row.status == 1 ? 'success' : 'danger'">
              {{ row.status == 1 ? '正常' : '异常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column align="center" label="操作" width="200px">
          <template #default="{ row }">
            <el-button @click="handleEdit(row)" type="primary" text bg>编辑</el-button>
            <el-popconfirm
              :title="`你确认要删除${row.username}吗？`"
              width="280"
              @confirm="handleDelete(row.id)"
            >
              <template #reference>
                <el-button type="primary" text bg>删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="searchParams.page"
        v-model:page-size="searchParams.pageSize"
        :total="total"
        :page-sizes="[3, 5, 7, 9]"
        background
        layout="prev, pager, next, jumper, ->, sizes, total"
        @size-change="handleSizeChange"
        @current-change="load"
      />
    </el-card>
    <el-dialog v-model="dialogVisible" :title="createUserParams.id ? '修改' : '新增'" width="500">
      <template #default>
        <el-form
          ref="createFormRef"
          :model="createUserParams"
          :rules="createRules"
          label-width="100px"
          style="width: 100%; padding-right: 50px"
          v-loading="loading"
        >
          <el-form-item label="用户名" prop="username">
            <!-- 如果createUserParams存在有id值，那么就是编辑的情况，就disabled -->
            <!-- !!createUserParams.id会根据id是否存在转换成boolean值 -->
            <el-input
              :disabled="!!createUserParams.id"
              v-model="createUserParams.username"
              placeholder="请输入用户名"
            />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              type="password"
              show-password
              v-model="createUserParams.password"
              placeholder="请输入密码"
            ></el-input>
          </el-form-item>
          <el-form-item label="姓名" prop="name">
            <el-input placeholder="请输入姓名" v-model="createUserParams.name"></el-input>
          </el-form-item>
          <el-form-item label="角色" prop="role">
            <el-select v-model="createUserParams.role" placeholder="请选择角色">
              <el-option label="学生" value="student" />
              <el-option label="管理员" value="admin" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态">
            <el-radio-group v-model="createUserParams.status">
              <el-radio :value="1">正常</el-radio>
              <el-radio :value="0">异常</el-radio>
            </el-radio-group>
          </el-form-item>
        </el-form>
      </template>
      <template #footer>
        <el-button @click="handleCancel" :disabled="dialogFormLoading" type="primary"
          >取消</el-button
        >
        <el-button @click="handleSubmit" type="primary" :loading="dialogFormLoading"
          >确定</el-button
        >
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref, nextTick } from 'vue'
import { reqGetUserPageList, reqCreateUser, reqUpdateUser, reqDeleteUser } from '@/api/user/index'
import type { UserInfo } from '@/api/user/type'
import { ElMessage } from 'element-plus'
//收集搜索及分页器相关参数
const searchParams = reactive({
  page: 1,
  pageSize: 5,
  keywords: ''
})
//收集一共搜索到用户的总个数
const total = ref<number>(0)
//控制“搜索”按钮的加载状态是否显示 + 是否给表单加载遮罩阻止操作
const loading = ref<boolean>(false)
// 控制对话框是否显示
const dialogVisible = ref<boolean>(false)
//控制创建用户对话框中确认按钮的加载状态是否显示
const dialogFormLoading = ref<boolean>(false)
//收集查询用户列表返回的数组
const userArr = ref<UserInfo[]>([])
//收集新增用户的数据
const createUserParams: any = reactive({
  id: null,
  username: '',
  password: '',
  name: '',
  email: '',
  phone: '',
  avatar: '',
  role: 'student',
  status: 1
})
//创建用户抽屉中的表单组件实例
const createFormRef = ref()
//创建用户抽屉的表单校验规则
const createRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { whitespace: true, message: '用户名不能全是空格', trigger: 'blur' },
    { min: 3, max: 5, message: '用户名需要大于2位小于6位', triggger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { whitespace: true, message: '密码不能全是空格', trigger: 'blur' },
    { min: 4, max: 11, message: '密码需要大于3位小于12位', trigger: 'blur' }
  ]
}

//页面挂载就开启第一次搜索（无keywords）
onMounted(() => {
  load()
})

//加载分页数据
const load = async (page = 1) => {
  //搜索按钮显示加载状态+表单遮罩
  loading.value = true
  try {
    //如果传入page就修改显示页面，没有就默认加载第一页
    searchParams.page = page
    const result = await reqGetUserPageList(searchParams)
    if (result.code == 200) {
      userArr.value = result.data.list
      total.value = result.data.total
    }
  } finally {
    loading.value = false
  }
}

//重置整个表单的方法
const resetForm = () => {
  Object.assign(createUserParams, {
    id: null,
    username: '',
    password: '',
    name: '',
    email: '',
    phone: '',
    avatar: '',
    role: 'student',
    status: 1
  })
}
//搜索按钮的回调
const handleSearch = () => {
  //默认加载第一页
  load(1)
}

//添加用户按钮的回调
const handleCreate = async () => {
  //重置收集新增用户数据的响应式对象
  resetForm()
  //显示dialog
  dialogVisible.value = true
  //等待dialog组件加载
  await nextTick()
  //清空上一次的校验提示
  createFormRef.value.clearValidate()
}

//分页器每页数量发生变化时的回调函数
const handleSizeChange = (limit: number) => {
  searchParams.pageSize = limit
  load(1)
}

//创建用户抽屉中取消按钮的回调
const handleCancel = () => {
  dialogVisible.value = false
}

//创建/更新用户对话框中确定按钮的回调
const handleSubmit = async () => {
  // 如果表单实例不存在或者还在提交状态就结束函数
  if (!createFormRef.value || dialogFormLoading.value) return
  //显示确定按钮的加载状态
  dialogFormLoading.value = true
  try {
    //表单校验如果没有通过就给valid返回false并return
    const valid = await createFormRef.value.validate().catch(() => false)
    if (!valid) return
    //有id就调用更新用户的接口，没有id就调用创建用户的接口
    let result = createUserParams.id
      ? await reqUpdateUser(createUserParams.id, createUserParams)
      : await reqCreateUser(createUserParams)
    if (result.code === 200) {
      //重新加载数据
      load()
      ElMessage.success('操作成功')
      //关闭对话框
      dialogVisible.value = false
    }
  } catch (error) {
    // 按当前项目的处理方式，接住由 Axios 拦截器抛出的reject Promise对象
    console.error('添加用户失败：', error)
  } finally {
    dialogFormLoading.value = false
  }
}

//表格中编辑按钮的回调
const handleEdit = async (row: UserInfo) => {
  //重置收集的信息
  resetForm()
  //显示对话框
  dialogVisible.value = true
  //等待dialog显示
  await nextTick()
  //清除表单中校验的提示
  createFormRef.value.clearValidate()
  //收集当前选择的用户的信息
  Object.assign(createUserParams, row)
}

//气泡确认框中确认删除的回调
const handleDelete = async (userId: number) => {
  let result = await reqDeleteUser(userId)
  if (result.code == 200) {
    ElMessage.success('删除用户成功')
    if (userArr.value.length > 1) {
      //保持在当前页码
      load(searchParams.page)
    } else {
      //回到第一页
      load(1)
    }
  }
}
</script>

<style scoped></style>
