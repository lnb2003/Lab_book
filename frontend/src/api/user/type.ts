export interface ResponseData {
  code: number
  message: string
  data?: any
}

//修改用户信息发送的请求ts类型
export interface UpdateRequestData {
  name: string | null
  email: string | null
  phone: string | null
  avatar: string | null
}

export interface UpdateResponseData extends ResponseData {
  data: {
    id: number
    username: string
    name: string
    role: string
    email: string | null
    phone: string | null
    avatar: string | null
    status: number
  }
}

export interface GetInfoResponseData extends ResponseData {
  data: {
    id: number
    username: string
    name: string
    role: string
    email: string | null
    phone: string | null
    avatar: string | null
    status: number
  }
}

export interface UpdatePasswordRequestData {
  oldPassword: string
  newPassword: string
}

export interface GetUserPageListRequestData {
  page: number
  pageSize: number
  keywords: string | null
}

//管路员创建用户发送请求的ts类型
export interface CreateUserRequestData {
  username: string
  password: string
  name: string
  email: string
  phone: string
  avatar: string
  role: string
  status: number
}

export interface UserInfo {
  id?: number
  username: string
  name: string
  role: string
  email?: string
  phone?: string
  avatar?: string
  status: number
  password?: string
}
