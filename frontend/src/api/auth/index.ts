import request from '@/utils/request'
import type {
  LoginRequestData,
  LoginResponseData,
  RegisterRequestData,
  RegisterResponseData
} from './type'

const API = {
  // 登录的请求地址
  LOGIN_URL: '/api/auth/login',
  // 注册的请求地址
  REGISTER_URL: '/api/auth/register'
} as const

//登录请求的接口
export const reqLogin = (data: LoginRequestData) => {
  return request.post<any, LoginResponseData>(API.LOGIN_URL, data)
}
//注册请求的接口
export const reqRegister = (data: RegisterRequestData) => {
  return request.post<any, RegisterResponseData>(API.REGISTER_URL, data)
}
