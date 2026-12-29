import request from '@/utils/request'
import type {
  CreateReservationRequestData,
  GetReservationPageListRequestData,
  Response,
  ReservationResponseData
} from './type'
const API = {
  //创建预约的地址
  CREATERESERVATION_URL: '/api/reservation',
  //获取预约记录列表的地址
  GETRESERVATIONPAGELIST_URL: '/api/reservation/list',
  //学生删除预约的地址
  CANCELRESERVATION_URL: '/api/reservation',
  //审核预约的地址
  AUDITRESERVATION_URL: '/api/reservation'
} as const

//创建预约的接口
export const reqCreateReservation = (data: CreateReservationRequestData) => {
  return request.post<any, any>(API.CREATERESERVATION_URL, {
    lab_id: data.labId,
    equipment_id: data.equipmentId,
    date: data.date,
    start_time: data.startTime,
    end_time: data.endTime,
    remark: data.remark
  })
}

//获取预约列表字段转换的函数
//data是输入的参数，类型不校验为any；返回值的数据类型是ReservationResponseData
export const fromReservationResponse = (data: any): ReservationResponseData => {
  return {
    id: data.id,
    userId: data.user_id,
    userName: data.user_name,
    labId: data.lab_id,
    labName: data.lab_name,
    equipmentId: data.equipment_id,
    equipmentName: data.equipment_name,
    type: data.type,
    date: data.date,
    startTime: data.start_time,
    endTime: data.end_time,
    remark: data.remark,
    status: data.status
  }
}

//获取预约记录的接口
export const reqGetReservationPageList = async (data: GetReservationPageListRequestData) => {
  const result = await request.get<any, any>(API.GETRESERVATIONPAGELIST_URL, {
    params: {
      page: data.page,
      page_size: data.pageSize,
      status: data.status
    }
  })

  if (result.code === 200 && result.data) {
    //字段命名规范转换 下划线->驼峰式
    result.data.list = result.data.list.map(fromReservationResponse)
  }

  return result
}

//删除预约记录的接口
export const reqCancelReservation = (reservationId: number) => {
  return request.put<any, Response>(`${API.CANCELRESERVATION_URL}/${reservationId}/cancel`)
}

//审核预约记录的接口
export const reqAuditReservation = (reservationId: number, status: number) => {
  return request.put<any, Response>(`${API.AUDITRESERVATION_URL}/${reservationId}/audit`, {
    status
  })
}
