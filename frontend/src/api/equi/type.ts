export interface Response {
  code: number
  message: string
}

export interface GetEquiListRequestData {
  page: number
  pageSize: number
  keywords: string | null
  labId: number | undefined
}

export interface Equipment {
  id: number
  labId: number
  labName: string | null
  name: string
  description: string | null
  img: string | null
  spec: string | null
  quantity: number
  status: number
}

export interface GetEquipmentListResponseData extends Response {
  data: {
    list: Equipment[]
    total: number
  }
}

export interface CreateEquipmentRequestData {
  labId: number
  name: string
  description: string | null
  img: string | null
  spec: string | null
  quantity: number
  status: number
}

export type UpdateEquipmentRequestData = CreateEquipmentRequestData

export interface CreateOrUpdateResponseData extends Response {
  data: Equipment
}
