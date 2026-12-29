import axios from 'axios'
import { getToken, logOut } from './auth'
import { ElMessage } from 'element-plus'

import router from '@/router'
// 创建一个独立的Axios实例
const service = axios.create({
  //从环境变量中读取接口基础地址
  baseURL: import.meta.env.VITE_API_BASE_URL,
  //请求时间为30秒
  timeout: 30000
})

//请求拦截器的配置
service.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      //在请求头中加入token
      config.headers.Authorization = `Bearer ${token}`
    }
    //Axios请求拦截器是管道式，return config给下一个config
    return config
  },
  (err) => Promise.reject(err)
)

//返回拦截器的配置
service.interceptors.response.use(
  (res) => {
    const data = res.data
    //401表示没有权限，需要重新登录
    if (data.code == 401) {
      logOut()
      router.push('/login')
      return Promise.reject(data)
    }
    if (data.code != 200) {
      //提示信息
      ElMessage.error(data.message || '请求失败')
      return Promise.reject(data)
    }
    //请求成功就返回data
    return data
  },
  (err) => {
    if (err.response) {
      //获取http状态码
      //有响应err身上才有response属性
      const httpStatusCode = err.response.status
      if (httpStatusCode == 401) {
        ElMessage.error('登录状态已失效，请重新登录')
        logOut()
        router.push('/login')
      } else {
        ElMessage.error(
          err.message ||
            err.response.data?.message ||
            err.response.data?.detail ||
            err.response.statusText ||
            '请求失败'
        )
      }
    } else {
      ElMessage.error('网络异常，请检查后端服务')
    }
    return Promise.reject(err)
  }
)

//默认暴露
export default service
