<template>
  <div>
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>我的预约记录</span>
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
      <div style="margin-bottom: 10px">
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
          <el-table-column label="预约状态">
            <template #default="{ row }">
              <el-tag :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作">
            <template #default="{ row }">
              <el-button v-if="row.status === 0" @click="handleCancel(row)" type="primary">
                取消
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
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
import { reqCancelReservation, reqGetReservationPageList } from '@/api/reservation/index'
import { ElMessage, ElMessageBox } from 'element-plus'
//表格中展示的数据
const tableData = ref<ReservationResponseData[]>([])
//一共检索到的数据数量
const total = ref<number>(0)
//搜索使用的参数
const searchParams = reactive<GetReservationPageListRequestData>({
  page: 1,
  pageSize: 10,
  status: null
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
  } catch (err) {
    console.log('获取预约列表失败', err)
  } finally {
    loading.value = false
  }
}

//页面显示数据条数发生变化时的回调函数
const handleSizeChange = (limit: number) => {
  searchParams.pageSize = limit
  //默认跳转到第一页
  load()
}

//取消预约按钮的回调
const handleCancel = (row: any) => {
  ElMessageBox.confirm(`确认删除预约记录[${row.labName}]?`, '确认删除', { type: 'warning' }).then(
    async () => {
      let result = await reqCancelReservation(row.id)
      if (result.code == 200) {
        ElMessage.success('取消预约成功')
        if (tableData.value.length > 1) {
          load(searchParams.page)
        } else {
          //如果删掉当前页没有数据就跳转到上一页或者第一页
          load(searchParams.page > 1 ? searchParams.page - 1 : 1)
        }
      }
    }
  )
}

onMounted(() => {
  //默认加载第一页
  load(1)
})
</script>

<style scoped></style>
