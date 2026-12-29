<template>
  <div>
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>预约管理</span>
        </div>
      </template>
      <div style="margin-bottom: 8px">
        <el-select
          placeholder="请选择状态"
          v-model="searchParams.status"
          style="width: 200px; margin-right: 15px"
          clearable
          @clear="handleSearch"
        >
          <el-option :value="0" label="待审核" />
          <el-option :value="1" label="已通过" />
          <el-option :value="2" label="已拒绝" />
          <el-option :value="3" label="已取消" />
        </el-select>
        <el-button @click="handleSearch" type="primary">查询</el-button>
      </div>
      <el-table
        :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#333' }"
        :data="tableData"
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column label="实验室" prop="labName"></el-table-column>
        <el-table-column label="预约类型">
          <template #default="{ row }">
            <el-tag :type="row.type == '实验室' ? 'success' : 'primary'">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="设备">
          <template #default="{ row }">
            {{ row.equipmentName || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="预约日期" prop="date"></el-table-column>
        <el-table-column label="预约时间段">
          <template #default="{ row }"> {{ row.startTime }} - {{ row.endTime }} </template>
        </el-table-column>
        <el-table-column label="备注" prop="remark"></el-table-column>
        <el-table-column label="预约人" prop="userName"> </el-table-column>
        <el-table-column label="预约状态">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="{ row }"
            ><el-button v-if="row.status === 0" @click="handleAudit(row, 1)" type="success">
              通过
            </el-button>
            <el-button v-if="row.status === 0" @click="handleAudit(row, 2)" type="danger">
              拒绝
            </el-button>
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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import type {
  ReservationResponseData,
  GetReservationPageListRequestData
} from '@/api/reservation/type'
import { reqGetReservationPageList, reqAuditReservation } from '@/api/reservation/index'
import { ElMessage, ElMessageBox } from 'element-plus'
//表格中展示的数据
const tableData = ref<ReservationResponseData[]>([])
//一共检索到的数据数量
const total = ref<number>(0)
//搜索使用的参数
const searchParams = reactive<GetReservationPageListRequestData>({
  page: 1,
  pageSize: 10,
  status: 0
})
//控制表格是否遮盖
const loading = ref<boolean>(false)

//判断预约状态的el-tag的函数
const statusType = (status: number) => {
  return { 0: 'warning', 1: 'success', 2: 'danger', 3: 'info' }[status] || '-'
}

//判断预约状态的文本的函数
const statusText = (status: number) => {
  return { 0: '待审核', 1: '已通过', 2: '已拒绝', 3: '已取消' }[status] || '-'
}

//搜索按钮的回调
const handleSearch = () => {
  searchParams.page = 1
  load()
}

//获取查询结果的函数
const load = async (page = 1) => {
  loading.value = true
  try {
    searchParams.page = page
    let result = await reqGetReservationPageList(searchParams)
    if (result.code == 200) {
      tableData.value = result.data.list
      total.value = result.data.total
    }
  } finally {
    loading.value = false
  }
}

//页面显示数据条数发生变化时的回调函数
const handleSizeChange = (limit: number) => {
  searchParams.pageSize = limit
  //默认跳转到第一页
  load(1)
}

//审核按钮的回调
const handleAudit = (row: any, status: number) => {
  const action = status == 1 ? '通过' : '拒绝'
  ElMessageBox.confirm(`${action} [${row.userName}]的预约？`, '审核', { type: 'warning' }).then(
    async () => {
      let result = await reqAuditReservation(row.id, status)
      if (result.code == 200) {
        ElMessage.success(`审核${action}`)
        load(1)
      }
    }
  )
}

//页面挂载触发
onMounted(() => {
  load(1)
})
</script>

<style scoped></style>
