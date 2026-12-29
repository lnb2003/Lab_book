<template>
  <div style="width: 90%; margin: 0 auto">
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>实验室管理</span>
        </div>
      </template>
      <div style="margin-bottom: 10px">
        <el-input
          placeholder="请输入实验室名称进行查询"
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
          >添加实验室</el-button
        >
      </div>
      <el-table
        border
        :data="labArr"
        style="width: 100%; margin-top: 40px"
        :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#000' }"
      >
        <el-table-column type="index" label="序号" width="80px" />
        <el-table-column align="center" prop="name" label="实验室名称" />
        <el-table-column align="center" prop="location" label="位置" />
        <el-table-column align="center" prop="description" label="简介" />
        <el-table-column align="center" prop="img" label="封面">
          <template #default="{ row }">
            <div style="min-width: 50px">
              <img
                v-show="row.img"
                style="display: block; height: 50px; width: 50px"
                :src="row.img"
                alt=""
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column align="center" prop="capacity" label="容量" />
        <el-table-column align="center" label="开放时间">
          <template #default="{ row }">
            {{ row.open_time || '未设置' }} - {{ row.close_time || '未设置' }}
          </template>
        </el-table-column>
        <el-table-column align="center" prop="status" label="状态" width="80px">
          <template #default="{ row }">
            <el-tag :type="row.status == 1 ? 'success' : 'danger'">
              {{ row.status == 1 ? '开启' : '关闭' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column align="center" label="操作" width="200px">
          <template #default="{ row }">
            <el-button @click="handleEdit(row)" type="primary" text bg>编辑</el-button>
            <el-popconfirm
              :title="`你确认要删除${row.name}吗？`"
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
    <el-dialog v-model="dialogVisible" :title="createLabParams.id ? '修改' : '新增'" width="500">
      <template #default>
        <el-form
          ref="createFormRef"
          :model="createLabParams"
          :rules="createRules"
          label-width="100px"
          style="width: 100%; padding-right: 50px"
          v-loading="dialogFormLoading"
        >
          <el-form-item label="实验室名称" prop="name">
            <!-- 如果createLabParams存在有id值，那么就是编辑的情况，就disabled -->
            <!-- !!createLabParams.id会根据id是否存在转换成boolean值 -->
            <el-input
              :disabled="!!createLabParams.id"
              v-model="createLabParams.name"
              placeholder="请输入实验室名称"
            />
          </el-form-item>
          <el-form-item label="位置" prop="location">
            <el-input v-model="createLabParams.location" placeholder="请输入实验室位置"></el-input>
          </el-form-item>
          <el-form-item label="简介" prop="description">
            <el-input
              type="textarea"
              placeholder="请输入简介"
              v-model="createLabParams.description"
            ></el-input>
          </el-form-item>
          <el-form-item label="封面" prop="img">
            <div style="width: 100px; height: 100px">
              <el-upload
                class="avatar-uploader"
                :http-request="handlerFileUpload"
                :show-file-list="false"
                accept="image/jpeg, image/png, image/gif, image/webp"
                :before-upload="beforeAvatarUpload"
              >
                <img v-if="createLabParams.img" :src="createLabParams.img" class="img" />
                <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
              </el-upload>
            </div>
          </el-form-item>
          <el-form-item label="容量" prop="capacity">
            <el-input-number
              :min="0"
              v-model="createLabParams.capacity"
              placeholder="请输入实验室容量"
            ></el-input-number>
          </el-form-item>
          <el-form-item label="开放时间" prop="openTime">
            <el-time-picker
              v-model="createLabParams.openTime"
              format="HH:mm"
              value-format="HH:mm"
              placeholder="开始时间"
            />
          </el-form-item>
          <el-form-item label="结束时间" prop="closeTime">
            <el-time-picker
              v-model="createLabParams.closeTime"
              format="HH:mm"
              value-format="HH:mm"
              placeholder="结束时间"
            />
          </el-form-item>
          <el-form-item label="状态">
            <el-radio-group v-model="createLabParams.status">
              <el-radio :value="1">开启</el-radio>
              <el-radio :value="0">关闭</el-radio>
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
import { ElMessage } from 'element-plus'
import type { FormRules } from 'element-plus'
import type { CreateLabRequstData, LabData } from '@/api/lab/type'
import { reqGetLabList, reqCreateLab, reqUpdateLab, reqDeleteLab } from '@/api/lab/index'
import { reqUploadFile } from '@/api/files/index'
import type { UploadProps } from 'element-plus'
//收集搜索及分页器相关参数
const searchParams = reactive({
  page: 1,
  pageSize: 5,
  keywords: ''
})
//收集一共搜索到实验室的总个数
const total = ref<number>(0)
//控制“搜索”按钮的加载状态是否显示
const loading = ref<boolean>(false)
//控制创建实验室对话框中确认按钮的加载状态是否显示
const dialogFormLoading = ref<boolean>(false)
// 控制对话框是否显示
const dialogVisible = ref<boolean>(false)
//收集查询实验室列表返回的数组
const labArr = ref<LabData[]>([])
const getDefaultLabForm = () => ({
  id: null as number | null,
  name: '',
  location: '',
  description: '',
  img: '',
  capacity: 0,
  openTime: '',
  closeTime: '',
  status: 1
})

const createLabParams = reactive(getDefaultLabForm())

//重置整个表单的方法
const resetForm = () => {
  Object.assign(createLabParams, getDefaultLabForm())
}
//创建实验室抽屉中的表单组件实例
const createFormRef = ref()
//创建用户抽屉的表单校验规则
const createRules: FormRules = {
  name: [
    { required: true, message: '请输入实验室名称', trigger: 'blur' },
    { whitespace: true, message: '实验室名称不能全为空格', trigger: 'blur' },
    { min: 3, max: 12, message: '实验室名称必须是3-12位', trigger: 'blur' }
  ]
}

//页面挂载就开启第一次搜索（无keywords）
onMounted(() => {
  load()
})

//加载分页数据
const load = async (page = 1) => {
  loading.value = true
  try {
    //默认加载第一页的数据
    searchParams.page = page
    const result = await reqGetLabList(searchParams)
    if (result.code == 200) {
      labArr.value = result.data.list
      total.value = result.data.total
    }
  } finally {
    loading.value = false
  }
}

//搜索按钮的回调
const handleSearch = () => {
  //搜索后自动跳转到第一页
  load(1)
}

//添加实验室按钮的回调
const handleCreate = async () => {
  //重置收集新增实验室数据的响应式对象（此时会给createLabParams对象添加id字段：空）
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

//创建实验室抽屉中取消按钮的回调
const handleCancel = () => {
  //关闭抽屉
  dialogVisible.value = false
}

//创建/更新实验室对话框中确定按钮的回调
const handleSubmit = async () => {
  if (!createFormRef.value || dialogFormLoading.value) return

  dialogFormLoading.value = true

  try {
    const valid = await createFormRef.value.validate().catch(() => false)
    if (!valid) return

    // 两个值都存在时，检查同一天内的开放时间顺序
    if (
      createLabParams.openTime &&
      createLabParams.closeTime &&
      createLabParams.closeTime <= createLabParams.openTime
    ) {
      ElMessage.error('结束时间必须晚于开放时间')
      return
    }

    //包装将要发送给创建实验室接口的请求数据 驼峰式 -> 下划线
    const payload: CreateLabRequstData = {
      name: createLabParams.name,
      location: createLabParams.location,
      description: createLabParams.description,
      img: createLabParams.img,
      capacity: Number(createLabParams.capacity),
      open_time: createLabParams.openTime || null,
      close_time: createLabParams.closeTime || null,
      status: createLabParams.status
    }

    const result =
      createLabParams.id !== null
        ? await reqUpdateLab({
            ...payload,
            id: createLabParams.id
          })
        : await reqCreateLab(payload)

    if (result.code === 200) {
      ElMessage.success('操作成功')
      dialogVisible.value = false
      await load()
    }
  } catch (error) {
    // 请求错误沿用现有 Axios 拦截器的提示
    console.error('保存实验室失败：', error)
  } finally {
    dialogFormLoading.value = false
  }
}

//表格中编辑按钮的回调
const handleEdit = async (row: LabData) => {
  // 将当前行的信息收集到createLabParams中
  //当从row身上拿到null或者undefined就使用空串代替
  Object.assign(createLabParams, {
    id: row.id,
    name: row.name,
    location: row.location ?? '',
    description: row.description ?? '',
    img: row.img ?? '',
    capacity: row.capacity ?? 0,
    openTime: row.open_time ?? '',
    closeTime: row.close_time ?? '',
    status: row.status
  })
  //调出对话框并清除上一次的校验提示
  dialogVisible.value = true
  await nextTick()
  createFormRef.value?.clearValidate()
}

//气泡确认框中确认删除的回调
const handleDelete = async (userId: number) => {
  let result = await reqDeleteLab(userId)
  if (result.code == 200) {
    ElMessage.success('删除用户成功')
    //如果当前页面还有数据就停留在这一页，如果数据没有了，就回到上一页
    if (labArr.value.length > 1) {
      load(searchParams.page)
    } else {
      load()
    }
  }
}

//文件上传的http请求
const handlerFileUpload = async ({ file }: any) => {
  try {
    let result = await reqUploadFile(file)
    if (result.code == 200) {
      createLabParams.img = result.data?.url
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
.avatar-uploader .img {
  width: 50px;
  height: 50px;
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
  width: 100px;
  height: 100px;
  text-align: center;
}
</style>
