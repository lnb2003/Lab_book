export interface Response {
  code: number
  message: string
}

export interface CreateReservationRequestData {
  labId: number
  equipmentId?: number | null
  date: string
  startTime: string
  endTime: string
  remark: string | null
}

export interface GetReservationPageListRequestData {
  page: number
  pageSize: number
  status: number | null
}

export interface GetReservationPageListResponseData extends Response {
  data: {
    list: ReservationResponseData[]
    total: number
  }
}

export interface ReservationResponseData {
  id: number
  userId: number
  userName: string | null
  labId: number
  labName: string | null
  equipmentId: number | null
  equipmentName: string | null
  type: string | null
  date: string
  startTime: string
  endTime: string
  remark: string | null
  status: number
}

export interface AuditReservation {
  status: number
}
