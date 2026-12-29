<template>
  <div style="width: 90%; margin: 0 auto">
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold"><span>实验室设备管理</span></div>
      </template>
      <div
        style="margin-bottom: 10px; display: flex; align-items: center; flex-wrap: wrap; gap: 15px"
      >
        <el-input
          v-model="searchParams.keywords"
          placeholder="请输入实验设备名称进行查询"
          style="width: 250px"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-select
          v-model="searchParams.labId"
          style="width: 220px"
          placeholder="请选择归属的实验室"
          clearable
          filterable
          :value-on-clear="null"
          :loading="labOptionsLoading"
          @change="handleSearch"
        >
          <el-option
            v-for="item in labOptions"
            :key="item.id"
            :value="item.id"
            :label="item.name"
          />
        </el-select>
        <el-button @click="handleSearch" :loading="loading" type="primary" icon="Search"
          >查询</el-button
        >
        <el-button @click="handleCreate" type="primary" icon="Plus">添加实验设备</el-button>
      </div>
      <el-table
        v-loading="loading"
        border
        :data="equiArr"
        style="width: 100%; margin-top: 40px"
        :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#000' }"
      >
        <el-table-column type="index" label="序号" width="80" />
        <el-table-column align="center" prop="name" label="设备名称" min-width="140" />
        <el-table-column align="center" label="归属实验室" min-width="160">
          <template #default="{ row }">{{
            row.labName || labOptions.find((item) => item.id === row.labId)?.name || '未设置'
          }}</template>
        </el-table-column>
        <el-table-column
          align="center"
          prop="spec"
          label="型号规格"
          min-width="140"
          show-overflow-tooltip
        />
        <el-table-column
          align="center"
          prop="description"
          label="设备说明"
          min-width="180"
          show-overflow-tooltip
        />
        <el-table-column align="center" label="图片" width="90">
          <template #default="{ row }">
            <img
              v-if="row.img"
              :src="row.img"
              alt="设备图片"
              style="display: block; width: 50px; height: 50px; object-fit: cover; margin: 0 auto"
            />
            <span v-else>未上传</span>
          </template>
        </el-table-column>
        <el-table-column align="center" prop="quantity" label="数量" width="90" />
        <el-table-column align="center" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">{{
              row.status === 1 ? '正常' : '维修'
            }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column align="center" label="操作" width="200">
          <template #default="{ row }">
            <el-button
              @click="handleEdit(row)"
              type="primary"
              text
              bg
              :disabled="deletingId === row.id"
              >编辑</el-button
            >
            <el-popconfirm
              :title="`你确认要删除${row.name}吗？`"
              :width="280"
              @confirm="handleDelete(row.id)"
            >
              <template #reference
                ><el-button
                  type="primary"
                  text
                  bg
                  :loading="deletingId === row.id"
                  :disabled="deletingId !== null"
                  >删除</el-button
                ></template
              >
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
    <el-dialog
      v-model="dialogVisible"
      :title="createEquiParams.id !== null ? '修改实验设备' : '新增实验设备'"
      width="500"
      :close-on-click-modal="!dialogFormLoading && !uploading"
      :close-on-press-escape="!dialogFormLoading && !uploading"
      :show-close="!dialogFormLoading && !uploading"
    >
      <template #default>
        <el-form
          ref="createFormRef"
          :model="createEquiParams"
          :rules="createRules"
          label-width="100px"
          style="width: 100%; padding-right: 50px"
          v-loading="dialogFormLoading"
        >
          <el-form-item label="设备名称" prop="name"
            ><el-input v-model="createEquiParams.name" placeholder="请输入设备名称" :maxlength="64"
          /></el-form-item>
          <el-form-item label="归属实验室" prop="labId">
            <el-select
              v-model="createEquiParams.labId"
              placeholder="请选择归属实验室"
              filterable
              :loading="labOptionsLoading"
              style="width: 100%"
            >
              <el-option
                v-for="item in labOptions"
                :key="item.id"
                :value="item.id"
                :label="item.name + (item.status === 0 ? '（已关闭）' : '')"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="型号规格" prop="spec"
            ><el-input
              v-model="createEquiParams.spec"
              placeholder="请输入型号规格"
              :maxlength="100"
          /></el-form-item>
          <el-form-item label="设备说明" prop="description"
            ><el-input
              v-model="createEquiParams.description"
              type="textarea"
              placeholder="请输入设备说明"
              :maxlength="500"
              show-word-limit
          /></el-form-item>
          <el-form-item label="设备图片" prop="img">
            <el-upload
              class="avatar-uploader"
              :http-request="handlerFileUpload"
              :show-file-list="false"
              accept="image/jpeg,image/png,image/gif,image/webp"
              :before-upload="beforeAvatarUpload"
              :disabled="uploading || dialogFormLoading"
            >
              <img
                v-if="createEquiParams.img"
                :src="createEquiParams.img"
                class="img"
                alt="设备图片"
              />
              <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
            </el-upload>
          </el-form-item>
          <el-form-item label="设备数量" prop="quantity"
            ><el-input-number
              v-model="createEquiParams.quantity"
              :min="0"
              :precision="0"
              :step="1"
              placeholder="请输入设备数量"
          /></el-form-item>
          <el-form-item label="状态" prop="status"
            ><el-radio-group v-model="createEquiParams.status"
              ><el-radio :value="1">正常</el-radio
              ><el-radio :value="0">维修</el-radio></el-radio-group
            ></el-form-item
          >
        </el-form>
      </template>
      <template #footer>
        <el-button @click="handleCancel" :disabled="dialogFormLoading || uploading" type="primary"
          >取消</el-button
        >
        <el-button
          @click="handleSubmit"
          type="primary"
          :loading="dialogFormLoading"
          :disabled="uploading"
          >确定</el-button
        >
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules, UploadProps } from 'element-plus'
import type { Equipment, CreateEquipmentRequestData } from '@/api/equi/type'
import type { LabData } from '@/api/lab/type'
import { reqGetEquipmentList, reqCreateEqui, reqUpdateEqui, reqDeleteEqui } from '@/api/equi'
import { reqGetLabList } from '@/api/lab'
import { reqUploadFile } from '@/api/files'

// 查询、分页和实验室筛选条件。
const searchParams = reactive({ page: 1, pageSize: 5, keywords: '', labId: undefined })
const total = ref(0)
const labOptions = ref<LabData[]>([])
const labOptionsLoading = ref(false)
const loading = ref(false)
const dialogFormLoading = ref(false)
const uploading = ref(false)
const dialogVisible = ref(false)
const deletingId = ref<number | null>(null)
const equiArr = ref<Equipment[]>([])
const createFormRef = ref<FormInstance>()
const getDefaultEquiForm = () => ({
  id: null as number | null,
  labId: null as number | null,
  name: '',
  description: '',
  img: '',
  spec: '',
  quantity: 1 as number | undefined,
  status: 1
})
const createEquiParams = reactive(getDefaultEquiForm())
const createRules: FormRules = {
  name: [
    { required: true, whitespace: true, message: '请输入设备名称，不能只包含空格', trigger: 'blur' }
  ],
  labId: [{ required: true, type: 'number', message: '请选择归属实验室', trigger: 'change' }],
  quantity: [
    {
      required: true,
      type: 'integer',
      min: 0,
      message: '设备数量必须是非负整数',
      trigger: ['blur', 'change']
    }
  ],
  status: [
    { required: true, type: 'enum', enum: [0, 1], message: '请选择有效的状态', trigger: 'change' }
  ]
}
const resetForm = () => Object.assign(createEquiParams, getDefaultEquiForm())

// 分页读取全部实验室，避免下拉框仅显示前100条。
const loadLabs = async () => {
  labOptionsLoading.value = true
  try {
    const options: LabData[] = []
    let page = 1
    while (true) {
      const result = await reqGetLabList({ page, pageSize: 100, keywords: '' })
      if (result.code !== 200) return
      options.push(...result.data.list)
      if (options.length >= result.data.total || result.data.list.length === 0) break
      page++
    }
    labOptions.value = options
  } catch (error) {
    console.error('加载实验室选项失败：', error)
  } finally {
    labOptionsLoading.value = false
  }
}

// 仅采用最新查询的响应，避免快速切换筛选时旧数据覆盖新数据。
let loadSequence = 0
const load = async (page = searchParams.page) => {
  const sequence = ++loadSequence
  searchParams.page = page
  loading.value = true
  try {
    const result = await reqGetEquipmentList({ ...searchParams, labId: searchParams.labId })
    if (sequence !== loadSequence || result.code !== 200) return
    equiArr.value = result.data.list
    total.value = result.data.total
    const lastPage = Math.max(1, Math.ceil(total.value / searchParams.pageSize))
    if (searchParams.page > lastPage) await load(lastPage)
  } catch (error) {
    console.error('加载设备列表失败：', error)
  } finally {
    if (sequence === loadSequence) loading.value = false
  }
}
const handleSearch = () => load(1)
const handleSizeChange = (limit: number) => {
  searchParams.pageSize = limit
  return load(1)
}
const handleCreate = async () => {
  if (dialogFormLoading.value || uploading.value) return
  resetForm()
  dialogVisible.value = true
  await nextTick()
  createFormRef.value?.clearValidate()
}
const handleEdit = async (row: Equipment) => {
  if (dialogFormLoading.value || uploading.value) return
  Object.assign(createEquiParams, {
    id: row.id,
    labId: row.labId,
    name: row.name,
    description: row.description ?? '',
    img: row.img ?? '',
    spec: row.spec ?? '',
    quantity: row.quantity,
    status: row.status
  })
  dialogVisible.value = true
  await nextTick()
  createFormRef.value?.clearValidate()
}
const handleCancel = () => {
  if (!dialogFormLoading.value && !uploading.value) dialogVisible.value = false
}
const handleSubmit = async () => {
  if (!createFormRef.value || dialogFormLoading.value || uploading.value) return
  dialogFormLoading.value = true
  try {
    const valid = await createFormRef.value.validate().catch(() => false)
    if (!valid || createEquiParams.labId === null || createEquiParams.quantity === undefined) return
    const payload: CreateEquipmentRequestData = {
      labId: createEquiParams.labId,
      name: createEquiParams.name.trim(),
      description: createEquiParams.description,
      img: createEquiParams.img,
      spec: createEquiParams.spec,
      quantity: createEquiParams.quantity,
      status: createEquiParams.status
    }
    const editing = createEquiParams.id !== null
    const result = editing
      ? await reqUpdateEqui(createEquiParams.id!, payload)
      : await reqCreateEqui(payload)
    if (result.code === 200) {
      ElMessage.success(editing ? '修改设备成功' : '添加设备成功')
      dialogVisible.value = false
      await load(editing ? searchParams.page : 1)
    }
  } catch (error) {
    console.error('保存设备失败：', error)
  } finally {
    dialogFormLoading.value = false
  }
}
const handleDelete = async (equiId: number) => {
  if (deletingId.value !== null) return
  deletingId.value = equiId
  try {
    const result = await reqDeleteEqui(equiId)
    if (result.code === 200) {
      ElMessage.success('删除设备成功')
      await load()
    }
  } catch (error) {
    console.error('删除设备失败：', error)
  } finally {
    deletingId.value = null
  }
}
const handlerFileUpload: UploadProps['httpRequest'] = async ({ file }) => {
  uploading.value = true
  try {
    const result = await reqUploadFile(file)
    if (result.code !== 200 || !result.data?.url) throw new Error(result.message || '上传失败')
    createEquiParams.img = result.data.url
    return result
  } finally {
    uploading.value = false
  }
}
const beforeAvatarUpload: UploadProps['beforeUpload'] = (rawFile) => {
  if (uploading.value || dialogFormLoading.value) return false
  if (!['image/jpeg', 'image/png', 'image/gif', 'image/webp'].includes(rawFile.type)) {
    ElMessage.error('只支持 JPG、PNG、GIF、WebP 格式')
    return false
  }
  if (rawFile.size > 2 * 1024 * 1024) {
    ElMessage.error('上传图片的大小不能超过2MB！')
    return false
  }
  return true
}
onMounted(() => {
  void load()
  void loadLabs()
})
</script>

<style scoped>
.avatar-uploader .img {
  width: 100px;
  height: 100px;
  display: block;
  object-fit: cover;
}
.avatar-uploader :deep(.el-upload) {
  width: 100px;
  height: 100px;
  border: 1px dashed var(--el-border-color);
  border-radius: 6px;
  cursor: pointer;
  overflow: hidden;
  transition: var(--el-transition-duration-fast);
}
.avatar-uploader :deep(.el-upload:hover) {
  border-color: var(--el-color-primary);
}
.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 100px;
  height: 100px;
  text-align: center;
}
</style>
