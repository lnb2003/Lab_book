import request from '@/utils/request'
import type { ChatRequest, ChatResponse } from './type'
import { getToken } from '@/utils/auth'

const API = {
  //AI对话的地址
  CHATAI_URL: '/api/ai/chat',
  //与AI对话流式输出的地址
  CHATSTREAM_URL: '/api/ai/chat/stream'
} as const

//AI对话的接口
export const reqChatAI = (data: ChatRequest) => {
  return request.post<any, ChatResponse>(API.CHATAI_URL, data, {
    //设置接口请求的超时时间
    timeout: 60000
  })
}

//AI对话流式输出的接口
export const reqChatAIStream = async (data: ChatRequest, onEvent: any) => {
  const baseUrl = import.meta.env.VITE_API_BASE_URL
  const token = getToken()
  const result = await fetch(API.CHATSTREAM_URL, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify(data)
  })
  if (result.status == 401) {
    throw new Error('登录已失效，请重新登录')
  }
  if (!result.ok || !result.body) {
    throw new Error('流式接口请求失败')
  }
  const contentType = result.headers.get('content-type') || ''
  if (!contentType.includes('text/event-stream')) {
    throw new Error('流式接口返回异常')
  }
  const reader = result.body.getReader()
  //获取一个解码器
  const decoder = new TextDecoder('utf-8')

  let buffer = ''
  while (true) {
    //value就是后端yield出来的json串
    const { done, value } = await reader.read() //{done: true, value: {}}
    if (done) break //结束的标识
    buffer += decoder.decode(value, { stream: true }) //stream: true表示后面可能还有字节
    const chunks = buffer.split('\n\n') //chunks是一个数组
    buffer = chunks.pop() as string //buffer可能是不完整的内容，留到下一轮继续拼接
    //chunk就是一个json
    for (const chunk of chunks) {
      const line = chunk
        .split('\n')
        .map((item) => item.trim())
        .find((item) => item.startsWith('data:'))
      if (!line) continue
      //去除“data：”
      const result = line.slice(5).trim()
      if (!result || result == '[DONE]') continue
      try {
        onEvent(JSON.parse(result))
      } catch {}
    }
  }
}
