//仅供页面 setup 函数使用
import { ref } from 'vue'
import { getUserInfo, setToken, setUserInfo } from './auth'
import type { UserData } from '@/api/auth/type'

//userInfo是一个响应式对象，userInfo.value身上的字段和getUserInfo()返回值的字段保持一致
const userInfo = ref(getUserInfo()) //响应式对象，可以随时更新最新的值

// hook函数
export function useUser() {
  function saveLoginData(data: any) {
    setToken(data.token)
    setUserInfo(data.user)
    userInfo.value = data.user
  }

  function updateUser(user: UserData) {
    setUserInfo(user)
    userInfo.value = user
  }

  function reloadUser() {
    userInfo.value = getUserInfo()
  }

  return {
    userInfo,
    saveLoginData,
    updateUser,
    reloadUser
  }
}
