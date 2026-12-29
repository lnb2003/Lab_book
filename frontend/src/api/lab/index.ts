import request from '@/utils/request'
import type {
  LabResponseData,
  GetLabListRequestData,
  GetLabListResponseData,
  CreateLabRequstData,
  UpdateLabRequestData
} from './type'
const API = {
  //获取实验室列表的地址
  GETLABLIST_URL: '/api/lab/list',
  //查询某一个实验室的详细信息的地址
  GETLAB_URL: '/api/lab',
  //添加实验室的地址
  CREATELAB_URL: '/api/lab',
  //更新实验室信息的地址
  UPDATELAB_URL: '/api/lab',
  //删除实验室信息的地址
  DELETELAB_URL: '/api/lab'
} as const

//获取实验室列表的接口
export const reqGetLabList = (data: GetLabListRequestData) => {
  return request.get<any, GetLabListResponseData>(API.GETLABLIST_URL, {
    params: {
      page: data.page,
      page_size: data.pageSize,
      keywords: data.keywords,
      status: data.status
    }
  })
}

//获取某一个实验室详细信息的接口
export const reqGetLab = (labId: number) => {
  return request.get<any, LabResponseData>(`${API.GETLAB_URL}/${labId}`)
}

//创建新的实验室对象的接口
export const reqCreateLab = (data: CreateLabRequstData) => {
  return request.post<any, LabResponseData>(API.CREATELAB_URL, data)
}

//修改实验室信息的接口
export const reqUpdateLab = (data: UpdateLabRequestData) => {
  return request.put<any, LabResponseData>(`${API.UPDATELAB_URL}/${data.id}`, data)
}

//删除实验室的接口
export const reqDeleteLab = (labId: number) => {
  return request.delete<any, any>(`${API.DELETELAB_URL}/${labId}`)
}
