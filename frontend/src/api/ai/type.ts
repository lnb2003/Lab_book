export interface Response {
  code: number
  message: string
}

export interface ChatResponse extends Response {
  data: ChatResponseData
}

export type ChatResponseData = ChatRequestData

export interface ChatRequest {
  messages: ChatRequestData[]
}

export interface ChatRequestData {
  role: string
  content: string
}
