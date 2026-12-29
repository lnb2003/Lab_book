import request from '@/utils/request'
import type {
  UpdateRequestData,
  UpdateResponseData,
  GetInfoResponseData,
  UpdatePasswordRequestData,
  GetUserPageListRequestData,
  ResponseData,
  CreateUserRequestData
} from './type'

const API = {
  // 获取当前登录用户信息的请求地址(GET请求)
  GETUSERINFO_URL: '/api/user/me',
  //修改当前登录用户信息的请求地址(PUT请求)
  UPDATEUSERINFO_URL: '/api/user/me',
  //修改当前登录用户密码的请求地址（PUT请求）
  UPDATEPASSWORD_URL: '/api/user/password',
  //分页模糊查询用户列表的请求地址
  GETUSERPAGELIST_URL: '/api/user/list',
  //管理员新增用户的请求地址
  CREATEUSER_URL: '/api/user',
  //管理员更新用户信息的请求地址
  UPDATEUSER_URL: '/api/user',
  //管理员删除用户信息的请求地址
  DELETEUSER_URL: '/api/user'
} as const

//获取当前用户信息的接口
export const reqGetUserInfo = () => {
  return request.get<any, GetInfoResponseData>(API.GETUSERINFO_URL)
}

//修改当前用户信息的接口
export const reqUpdateUserInfo = (data: UpdateRequestData) => {
  return request.put<any, UpdateResponseData>(API.UPDATEUSERINFO_URL, data)
}

//修改当前用户密码的接口
export const reqUpdatePassword = (data: UpdatePasswordRequestData) => {
  return request.put<any, ResponseData>(API.UPDATEPASSWORD_URL, {
    old_password: data.oldPassword,
    new_password: data.newPassword
  })
}

//查询用户列表的接口 ***这里的传参使用了对象传参
export const reqGetUserPageList = (data: GetUserPageListRequestData) => {
  return request.get<any, any>(API.GETUSERPAGELIST_URL, {
    params: {
      page: data.page,
      page_size: data.pageSize,
      keywords: data.keywords
    }
  })
}

//管理员新增用户的接口
export const reqCreateUser = (data: CreateUserRequestData) => {
  return request.post<any, ResponseData>(API.CREATEUSER_URL, data)
}

//管理员更新用户信息的接口
export const reqUpdateUser = (userId: number, data: CreateUserRequestData) => {
  return request.put<any, ResponseData>(`${API.UPDATEUSER_URL}/${userId}`, data)
}

//管理员删除用户的接口
export const reqDeleteUser = (userId: number) => {
  return request.delete<any, ResponseData>(`${API.DELETEUSER_URL}/${userId}`)
}
