<template>
  <div>
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>AI智能助手</span>
        </div>
      </template>

      <div
        ref="listRef"
        style="
          height: 80vh;
          overflow-y: auto;
          padding: 8px 4px;
          border-radius: 8px;
          background-color: #fafafa;
        "
      >
        <div
          v-for="(item, index) in messagesParams"
          :key="index"
          :style="{
            display: 'flex',
            justifyContent: item.role == 'user' ? 'flex-end' : 'flex-start',
            marginBottom: '12px'
          }"
        >
          <div
            :style="{
              maxWidth: '70%',
              padding: '10px 12px',
              margin: '10px 20px',
              borderRadius: '8px',
              backgroundColor: item.role == 'user' ? '#409eff' : '#fff',
              color: item.role == 'user' ? '#fff' : '#333',
              lineHeight: '1.6',
              boxShadow: '0 1px 2px rgba(0, 0, 0, 0.15)'
            }"
          >
            <!-- 当前进行中的状态 -->
            <div
              v-if="item.role == 'assistant' && item.status"
              style="margin-bottom: 6px; font-size: 12px; color: #909399"
            >
              {{ item.status }}
            </div>

            <!-- 工具调用过程 -->
            <div
              v-for="(step, stepIndex) in item.steps"
              :key="stepIndex"
              style="margin-bottom: 4px; font-size: 12px; color: #909399"
            >
              {{ step }}
            </div>

            <!-- 消息正文 -->
            <div v-html="parseMarkdown(item.content)"></div>
          </div>
        </div>
      </div>

      <!-- 输入框 -->
      <div style="margin-top: 20px; display: flex; gap: 10px; align-items: flex-end">
        <el-input
          v-model="current_message"
          type="textarea"
          :rows="2"
          placeholder="问问实验室相关问题"
          @keydown.enter.exact.prevent="handleSend"
          @keydown.enter.shift.stop
        ></el-input>

        <el-button @click="handleSend" type="primary" :loading="loading"> 发送 </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, reactive, onMounted } from 'vue'
import { reqChatAI, reqChatAIStream } from '@/api/ai/index'
import { storeToRefs } from 'pinia'
import { useAiChatStore } from '@/stores/aiChat'
import { marked } from 'marked'
import DOMPurify from 'dompurify' //过滤危险的HTML，防止XSS攻击
import { ElMessage } from 'element-plus'

const chatStore = useAiChatStore()
const { messages: messagesParams, loading } = storeToRefs(chatStore)
//关联本次输入给大模型的信息
const current_message = ref<string>('')

//保存对话显示窗中的行组件
const listRef = ref()

//控制滚动条滚动
const scrollToBottom = () => {
  nextTick(() => {
    const elem = listRef.value
    if (elem) {
      elem.scrollTop = elem.scrollHeight
    }
  })
}

onMounted(scrollToBottom)

// //发送按钮的回调
// const handleSend = async () => {
//   const input = current_message.value.trim()
//   //当文本框中的内容是空的 | 大模型正在交互的时候不能发送信息
//   if (!input || loading.value) return
//   messagesParams.value.push({ role: 'user', content: input })
//   //清空本次的输入
//   current_message.value = ''
//   loading.value = true
//   scrollToBottom()
//   try {
//     const history = messagesParams.value.filter((item) => {
//       return item.role == 'user' || item.role == 'assistant'
//     })
//     const data = { messages: history }
//     let result = await reqChatAI(data)
//     if (result.code == 200) {
//       messagesParams.value.push(result.data)
//       scrollToBottom()
//     }
//   } finally {
//     loading.value = false
//   }
// }

//将markdown字符串转换为安全的HTML字符串
const parseMarkdown = (text: string) => {
  if (!text) return ''
  marked.setOptions({ breaks: true }) //吧\n转换成<br>
  //使用marked解析，然后用DOMPurify清理
  const rawHtml = marked.parse(text)
  return DOMPurify.sanitize(rawHtml as string)
}

//发送按钮的回调
const handleSend = async () => {
  const text = current_message.value.trim()
  if (!text || loading.value) return

  messagesParams.value.push({ role: 'user', content: text })
  current_message.value = ''
  loading.value = true
  scrollToBottom()
  //必须使用reactive：普通对象push后再改字段，视图可能不更新
  const assistant = reactive({
    role: 'assistant',
    content: '', //正文：依靠token一点点拼
    status: '正在思考...', //当前状态的文案
    steps: [] as string[] //过程流水，不进入下次history
  })
  messagesParams.value.push(assistant)
  const history = messagesParams.value
    .filter((item: any) => item.role == 'user' || item.role == 'assistant')
    .slice(0, -1) //去除刚插入的空助手，避免把空content送回去
    //只保留role/content：status、steps丢掉
    .map(({ role, content }: { role: string; content: string }) => ({
      role,
      content
    }))
  try {
    //第二个参数是回调，每解析出一条SSE事件就进入一次
    await reqChatAIStream({ messages: history }, (evt: any) => {
      if (evt.type == 'status') {
        assistant.status = evt.message || '正在思考...'
      } else if (evt.type == 'tool_start') {
        const label = evt.label || evt.name || '工具'
        assistant.status = `正在${label}...`
        assistant.steps.push(`开始：${label}`)
      } else if (evt.type == 'tool_end') {
        const label = evt.label || evt.name || '工具'
        assistant.status = `${label}完成`
        if (evt.preview) {
          assistant.steps.push(`输出结果${evt.preview}`)
        }
      } else if (evt.type == 'token') {
        assistant.content += evt.content || '' //打字机：追加，不是覆盖
        assistant.status = '' //开始出字之后就清掉【正在...】，避免叠在一起
      } else if (evt.type == 'done') {
        assistant.status = ''
        //注意：不要在这里append一整段正文，否则会双份
      } else if (evt.type == 'error') {
        assistant.status = ''
        if (!assistant.content) {
          assistant.content = evt.message || '请求失败'
        }
        ElMessage.error(evt.message || '请求失败')
      }
      scrollToBottom()
    })
  } catch (err) {
    assistant.status = ''

    const message = err instanceof Error ? err.message : '网络异常'

    if (!assistant.content) {
      assistant.content = message
    }

    ElMessage.error(message)
  } finally {
    loading.value = false
    assistant.status = ''
    scrollToBottom()
  }
}
</script>

<style scoped></style>
