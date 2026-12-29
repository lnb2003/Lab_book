export interface ResponseData {
  code: number
  message: string
}

export interface LabResponseData extends ResponseData {
  data: LabData
}

export interface LabData {
  id: number
  name: string
  location: string | null
  description: string | null
  img: string | null
  capacity: number
  open_time: string | null
  close_time: string | null
  status: number
}

export interface GetLabListRequestData {
  page: number
  pageSize: number
  keywords: string | null
  status?: number | null
}

export interface GetLabListResponseData extends ResponseData {
  data: {
    list: LabData[]
    total: number
  }
}

export interface CreateLabRequstData {
  name: string
  location: string | null
  description: string | null
  img: string | null
  capacity: number
  open_time: string | null
  close_time: string | null
  status: number
}

export interface UpdateLabRequestData extends CreateLabRequstData {
  id: number
}
