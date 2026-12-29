<template>
  <el-dialog
    :model-value="visible"
    title="预约"
    width="500"
    @open="formRef.resetFields()"
    @close="emit('update:visible', false)"
  >
    <el-form
      ref="formRef"
      :rules="rules"
      :model="reservationParams"
      label-width="100px"
      style="width: 100%; padding-right: 30px; padding-top: 16px"
      v-loading="loading"
    >
      <el-form-item label="实验室：">
        <el-input :model-value="labName" disabled></el-input>
      </el-form-item>
      <el-form-item label="设备：">
        <el-input :model-value="equipmentName" disabled></el-input>
      </el-form-item>
      <el-form-item label="预约日期：" prop="date">
        <el-date-picker
          v-model="reservationParams.date"
          type="date"
          format="YYYY-MM-DD"
          value-format="YYYY-MM-DD"
          placeholder="请选择日期"
          style="width: 100%"
        />
      </el-form-item>
      <el-form-item label="开始时间：" prop="startTime">
        <el-time-picker
          v-model="reservationParams.startTime"
          format="HH:mm"
          value-format="HH:mm"
          placeholder="请选择开始时间"
          style="width: 100%"
        ></el-time-picker>
      </el-form-item>
      <el-form-item label="结束时间：" prop="endTime">
        <el-time-picker
          v-model="reservationParams.endTime"
          format="HH:mm"
          value-format="HH:mm"
          placeholder="请选择结束时间"
          style="width: 100%"
        ></el-time-picker>
      </el-form-item>
      <el-form-item label="备注">
        <el-input type="textarea" v-model="reservationParams.remark" placeholder="请输入备注信息" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { reqCreateReservation } from '@/api/reservation'
import { ElMessage } from 'element-plus'
import { ref, reactive } from 'vue'

//获取表单组件
const formRef = ref()

const validateEndTime = (_rule: any, value: string, callback: any) => {
  if (!value) {
    callback(new Error('请选择结束时间'))
    return
  }
  if (!reservationParams.startTime) {
    callback(new Error('请先选择开始时间'))
    return
  }
  if (value <= reservationParams.startTime) {
    callback(new Error('结束时间必须晚于开始时间'))
    return
  }
  callback()
}
//表单校验的规则
const rules = {
  date: [{ required: true, message: '请选择预约日期', trigger: 'change' }],
  start_time: [{ required: true, message: '请选择开始时间', trigger: 'change' }],
  end_time: [
    { required: true, message: '请选择结束时间', trigger: 'change' },
    { validator: validateEndTime, trigger: 'change' }
  ]
}
//收集表单信息
const reservationParams = reactive({
  date: '',
  startTime: '',
  endTime: '',
  remark: ''
})
//控制加载状态
const loading = ref<boolean>(false)
//确定按钮的加载状态
const submitting = ref<boolean>(false)

//从父组件传递到子组件中全部的变量
const props = defineProps({
  visible: Boolean,
  labId: Number,
  labName: String,
  equipmentId: Number,
  equipmentName: String
})
//发射函数 update前缀是Vue规定的，visible是子组件中变量的名称
const emit = defineEmits(['update:visible'])

//确定按钮的回调
const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    let result = await reqCreateReservation({
      labId: props.labId as number,
      equipmentId: props.equipmentId,
      ...reservationParams
    })
    if (result.code == 200) {
      ElMessage.success('预约已提交，请等待审核')
      //通知父组件关闭对话框
      emit('update:visible', false)
    }
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped></style>
