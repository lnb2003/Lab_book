import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface ChatItem {
  role: 'user' | 'assistant'
  content: string
  status?: string
  steps?: string[]
}

const initialMessages = (): ChatItem[] => [
  {
    role: 'assistant',
    content: '您好，我是实验室助手。你可以说让我去帮你预约实验室或者实验设备。还可以询问具体实验室信息。'
  }
]

export const useAiChatStore = defineStore('aiChat', () => {
  const messages = ref<ChatItem[]>(initialMessages())
  const loading = ref(false)

  const reset = () => {
    messages.value = initialMessages()
    loading.value = false
  }

  return { messages, loading, reset }
})
