import { getActivePinia } from 'pinia'
import { useAiChatStore } from '@/stores/aiChat'
import type { UserData } from '@/api/auth/type'

//存储token、存储用户信息、获取token、用户信息、删除token
const TOKEN_KEY = 'token'
const USER_KEY = 'userInfo'

//获取用户token
export const getToken = () => {
  return localStorage.getItem(TOKEN_KEY)
}

//存储用户token
export const setToken = (token: string) => {
  localStorage.setItem(TOKEN_KEY, token)
}

//删除用户token
export const removeToekn = () => {
  localStorage.removeItem(TOKEN_KEY)
}

//存储用户信息
export const setUserInfo = (userInfo: UserData) => {
  //把userInfo对象转换成字符串存入浏览器本地
  localStorage.setItem(USER_KEY, JSON.stringify(userInfo))
}

//获取用户信息
export const getUserInfo = () => {
  const str = localStorage.getItem(USER_KEY)
  //从浏览器本地存储的字符串转换成对象
  return str ? JSON.parse(str) : null
}

//删除用户信息
export const removeUerInfo = () => {
  localStorage.removeItem(USER_KEY)
}

//用户登出
export const logOut = () => {
  const pinia = getActivePinia()
  if (pinia) useAiChatStore(pinia).reset()
  removeToekn()
  removeUerInfo()
}
