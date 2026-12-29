<template>
  <div>
    <el-card
      ><template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <div style="font-size: 16px; font-weight: bold">
            <span>{{ lab?.name || '实验室' }}设备列表</span>
          </div>
          <div>
            <el-button @click="handleReserveLab" type="primary">预约实验室</el-button>
            <el-button @click="$router.push('/lablist')">返回实验室列表</el-button>
          </div>
        </div>
      </template>
      <div
        v-if="lab"
        style="color: #666; background-color: #f4f5ff; padding: 10px; border-radius: 8px"
      >
        <div style="margin-bottom: 10px">简介：{{ lab.description }}</div>
        <div>
          位置：{{ lab.location }} <span style="margin: 0 10px">|</span> 容纳：{{ lab.capacity }}
          <span style="margin: 0 10px">|</span> 开放时间：{{
            lab.open_time && lab.close_time ? `${lab.open_time} - ${lab.close_time}` : '-'
          }}
        </div>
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
            <div style="display: flex; align-items: center; min-height: 80px">
              <el-image
                v-if="row.img"
                :src="row.img"
                :preview-src-list="[row.img]"
                :preview-teleported="true"
                alt="设备图片"
                style="
                  display: block;
                  width: 50px;
                  height: 50px;
                  object-fit: cover;
                  margin: 0 auto;
                  border-radius: 8px;
                "
              />
              <span v-else>未上传</span>
            </div>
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
              @click="handleReserveEquipment(row)"
              type="primary"
              text
              bg
              :disabled="!row.status"
              >预约</el-button
            >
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
        @current-change="loadEqui"
      />
    </el-card>
    <!-- 父组件向子组件传参的时候，reserveVisible需要双向绑定，
     因为当子组件关闭的时候父组件中的reserveVisible也需要改为false -->
    <reservation-dialog
      v-model:visible="reserveVisible"
      :lab-id="lab?.id"
      :lab-name="lab?.name"
      :equipment-id="currentEquipment?.id"
      :equipment-name="currentEquipment?.name"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive, watch } from 'vue'
import type { Equipment } from '@/api/equi/type'
import { reqGetLab } from '@/api/lab/index'
import { ElMessage } from 'element-plus'
import { useRoute, useRouter } from 'vue-router'
import { reqGetEquipmentList } from '@/api/equi'
import ReservationDialog from '@/components/reservationDialog.vue'

//当前页面的实验室
const lab = ref<any>(null)
//获取当前路由
const route = useRoute()
//获取路由器实例
const $router = useRouter()
//存储查询参数
const searchParams = reactive({
  page: 1,
  pageSize: 5,
  keywords: '',
  labId: Number(route.query.lab_id) || undefined
})
//存储查询到的实验设备数量
const total = ref<number>(0)
//控制表格的加载状态
const loading = ref<boolean>(false)
//保存当前实验室的设备信息
const equiArr = ref<Equipment[]>([])
// const deletingId = ref<number | null>(null)
//控制是否显示预约对话框
const reserveVisible = ref<boolean>(false)
//当前预约的设备对象
const currentEquipment = ref<Equipment>()

//获取当前实验室的信息
const loadLab = async () => {
  if (!searchParams.labId) {
    ElMessage.error('缺少实验室查询条件[lab_id]')
    return
  }
  try {
    const result = await reqGetLab(searchParams.labId)
    if (result.code == 200) {
      lab.value = result.data
    }
  } catch (error) {
    console.error('获取实验室详情失败', error)
  }
}

//获取当前实验室中实验设备的信息
const loadEqui = async (page = 1) => {
  loading.value = true
  try {
    searchParams.page = page
    const result = await reqGetEquipmentList(searchParams)
    if (result.code == 200) {
      equiArr.value = result.data.list
      total.value = result.data.total
    }
  } finally {
    loading.value = false
  }
}

//预约实验室按钮的回调
const handleReserveLab = () => {
  currentEquipment.value = undefined
  reserveVisible.value = true
}

//页面挂载之后发送请求获取当前实验室信息
onMounted(() => {
  if (!searchParams.labId) {
    ElMessage.error('缺少实验室查询条件[lab_id]')
    return
  }
  loadLab()
  loadEqui()
})

//分页器页面显示数量发生变化的回调函数
const handleSizeChange = (limit: number) => {
  searchParams.pageSize = limit
  //默认回到第一页
  loadEqui()
}

//表格中预约实验设备按钮的回调
const handleReserveEquipment = (equipment: any) => {
  currentEquipment.value = equipment
  reserveVisible.value = true
}

//监听路由中的路径参数，观察lab_id是否变化
watch(
  () => route.query.lab_id,
  (newId: any) => {
    searchParams.labId = Number(newId)
    searchParams.page = 1
    loadLab()
    loadEqui()
  }
)
</script>

<style scoped></style>
