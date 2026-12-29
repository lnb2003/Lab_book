export interface ResponseData {
  code: number
  message: string
}

//登录接口发送的数据ts类型
export interface LoginRequestData {
  username: string
  password: string
}

export interface UserData {
  id?: number
  username: string
  name: string
  role: string
  email: string | null
  phone: string | null
  avatar: string | null
  status?: number
}

//登录接口返回的响应数据ts类型
export interface LoginResponseData extends ResponseData {
  data: {
    token: string
    user: UserData
  }
}

//注册接口发送的数据ts类型
export interface RegisterRequestData {
  username: string
  password: string
  confirmPassword: string
}

//注册接口返回的响应的数据ts类型
export type RegisterResponseData = ResponseData
