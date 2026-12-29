import request from '@/utils/request'
import type {
  Response,
  GetEquipmentListResponseData,
  GetEquiListRequestData,
  CreateEquipmentRequestData,
  UpdateEquipmentRequestData,
  CreateOrUpdateResponseData
} from './type'

const API = {
  //获取实验设备列表的地址
  GETEUQILIST_URL: '/api/equi/list',
  //创建实验设备的地址
  CREATEEQUI_URL: '/api/equi',
  //更新实验设备信息的地址
  UPDATEEQUI_URL: '/api/equi',
  //删除实验设备的地址
  DELETEEQUI_URL: '/api/equi'
} as const

// 获取实验设备列表的接口
//参数是配置对象
export const reqGetEquipmentList = async (data: GetEquiListRequestData) => {
  const result = await request.get<any, GetEquipmentListResponseData>(API.GETEUQILIST_URL, {
    params: {
      page: data.page,
      page_size: data.pageSize,
      keywords: data.keywords,
      lab_id: data.labId
    }
  })

  if (result.code === 200) {
    result.data.list = result.data.list.map((item: any) => {
      //拿到每个item身上的所有字段的属性值
      //...rest会保留键值对
      const { lab_id, lab_name, ...rest } = item
      return {
        ...rest,
        labId: lab_id,
        labName: lab_name
      }
    })
  }

  return result
}

//参数是请求体
export const reqCreateEqui = (data: CreateEquipmentRequestData) => {
  return request.post<any, CreateOrUpdateResponseData>(API.CREATEEQUI_URL, {
    lab_id: data.labId,
    name: data.name,
    description: data.description,
    img: data.img,
    spec: data.spec,
    quantity: data.quantity,
    status: data.status
  })
}

export const reqUpdateEqui = (equiId: number, data: UpdateEquipmentRequestData) => {
  return request.put<any, CreateOrUpdateResponseData>(`${API.UPDATEEQUI_URL}/${equiId}`, {
    lab_id: data.labId,
    name: data.name,
    description: data.description,
    img: data.img,
    spec: data.spec,
    quantity: data.quantity,
    status: data.status
  })
}

export const reqDeleteEqui = (equiId: number) =>
  request.delete<any, Response>(`${API.DELETEEQUI_URL}/${equiId}`)
