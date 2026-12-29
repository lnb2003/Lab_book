<template>
  <div>
    <el-card
      ><template #header>
        <div style="font-size: 16px; font-weight: bold"><span>实验室列表</span></div>
      </template>
      <div style="margin-top: 10px">
        <el-input
          placeholder="请输入名称查询"
          v-model="searchParams.keywords"
          style="width: 240px; margin-right: 10px"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        ></el-input>
        <el-button type="primary" size="default" @click="handleSearch">查询</el-button>
      </div>
      <div style="margin-top: 40px">
        <el-row :gutter="16" v-loading="loading">
          <el-col v-for="item in labArr" :key="item.id" :span="6" style="margin-bottom: 16px">
            <el-card shadow="hover">
              <img
                v-if="item.img"
                :src="item.img"
                alt=""
                style="
                  display: block;
                  width: 100%;
                  height: 250px;
                  object-fit: cover;
                  border-radius: 10px;
                "
              />
              <div
                v-else
                style="width: 100%; height: 150px; background-color: #f5f7fa; border-radius: 10px"
              ></div>
              <div style="font-size: 16px; font-weight: bold">
                {{ item.name }}
              </div>
              <div style="font-size: 13px; margin-top: 5px; color: #666">
                位置：{{ item.location || '-' }}
              </div>
              <div style="font-size: 13px; margin-top: 5px; color: #666">
                容量：{{ item.capacity || '-' }}
              </div>
              <div style="font-size: 13px; margin-top: 5px; color: #666">
                开放时间：{{
                  item.open_time && item.close_time ? `${item.open_time} - ${item.close_time}` : '-'
                }}
              </div>
              <div style="margin-top: 12px; display: flex; gap: 15px">
                <el-button @click="handleViewEquiment(item)" size="small" style="flex: 1"
                  >查看设备</el-button
                >
                <el-button @click="handleReserve(item)" type="primary" size="small" style="flex: 1"
                  >预约</el-button
                >
              </div>
            </el-card>
          </el-col>
          <reservation-dialog
            v-model:visible="resereVisible"
            :lab-id="currentLab?.id"
            :lab-name="currentLab?.name"
          />
        </el-row>
        <el-pagination
          v-model:current-page="searchParams.page"
          v-model:page-size="searchParams.pageSize"
          :total="total"
          :page-sizes="[4, 8, 12, 16]"
          background
          layout="prev, pager, next, jumper, ->, sizes, total"
          @size-change="handleSizeChange"
          @current-change="load"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import type { LabData } from '@/api/lab/type'
import { reqGetLab, reqGetLabList } from '@/api/lab/index'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import ReservationDialog from '@/components/reservationDialog.vue'
//保存查询信息的对象
const searchParams = reactive({
  page: 1,
  pageSize: 8,
  keywords: '',
  status: null
})
//控制“搜索”按钮的加载状态
const loading = ref<boolean>(false)
//收集检索得到的实验室列表
const labArr = ref<LabData[]>([])
//一共查询检索的实验室数量
const total = ref<number>(0)
//获取路由器实例
const $router = useRouter()
//控制预约对话框是否显示
const resereVisible = ref<boolean>(false)
//保存当前点击的实验室名称
const currentLab = ref<LabData | null>(null)

//发请求获取检索结果
const load = async (page: number = 1) => {
  loading.value = true
  searchParams.page = page
  try {
    let result = await reqGetLabList(searchParams)
    if (result.code == 200) {
      labArr.value = result.data.list
      total.value = result.data.total
    }
  } finally {
    loading.value = false
  }
}

//页面挂载之后发送请求获取实验室列表
onMounted(() => {
  load(1)
})

//搜索按钮的回调
const handleSearch = () => {
  searchParams.page = 1
  load()
}

//每页显示数量变化时的回调
const handleSizeChange = () => {
  load(1)
}

//查看设备按钮的回调
const handleViewEquiment = (item: LabData) => {
  $router.push({ path: '/lab-equipment', query: { lab_id: item.id } })
}

//预约按钮的回调
const handleReserve = (item: LabData) => {
  //拿到当前选中的实验室对象
  currentLab.value = item
  resereVisible.value = true
}
</script>

<style scoped></style>
