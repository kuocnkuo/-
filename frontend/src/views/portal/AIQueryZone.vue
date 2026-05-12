<template>
  <div class="ai-page">
    <div class="page-header">
      <el-button @click="$router.back()" :icon="ArrowLeft" circle />
      <h2>🤖 个人 AI 查询专区</h2>
      <el-tag type="warning" effect="plain" size="small">AI 仅供参考</el-tag>
    </div>

    <!-- 免责声明 -->
    <el-alert
      type="warning"
      :closable="true"
      show-icon
      style="margin-bottom:16px;border-radius:12px"
    >
      <template #title>AI 回答基于老人健康数据，仅供家属参考，不构成医疗诊断或处方建议。如有紧急状况请立即联系医护人员。</template>
    </el-alert>

    <!-- 快捷问题 -->
    <div class="quick-questions">
      <p class="quick-label">快速提问：</p>
      <div class="quick-btns">
        <el-button
          v-for="q in quickQuestions" :key="q"
          size="small" round
          @click="sendMessage(q)"
          :disabled="isStreaming"
        >{{ q }}</el-button>
      </div>
    </div>

    <!-- 对话区 -->
    <div class="chat-container" ref="chatContainer">
      <div v-if="messages.length === 0" class="chat-empty">
        <el-icon size="48" color="#C0C4CC"><ChatDotRound /></el-icon>
        <p>有任何关于健康、用药或生活的疑问，直接问我吧</p>
      </div>
      <div v-for="(msg, i) in messages" :key="i" class="msg-row" :class="msg.role">
        <div v-if="msg.role === 'assistant'" class="avatar ai-avatar">🤖</div>
        <div class="bubble" :class="msg.role">
          <span v-if="msg.role === 'assistant' && isStreaming && i === messages.length - 1">
            {{ msg.content }}<span class="cursor">|</span>
          </span>
          <span v-else>{{ msg.content }}</span>
        </div>
        <div v-if="msg.role === 'user'" class="avatar user-avatar">👨‍👩‍👧</div>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="input-area">
      <el-input
        v-model="inputText"
        placeholder="输入您的问题..."
        :disabled="isStreaming"
        @keydown.enter.exact.prevent="sendMessage()"
        clearable
        size="large"
      />
      <el-button
        type="primary"
        size="large"
        :loading="isStreaming"
        @click="sendMessage()"
        :disabled="!inputText.trim()"
      >
        {{ isStreaming ? '回答中...' : '发送' }}
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ArrowLeft } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const auth = useAuthStore()
const messages = ref([])
const inputText = ref('')
const isStreaming = ref(false)
const chatContainer = ref(null)
const conversationId = ref(null)

const quickQuestions = [
  '分析本月健康趋势',
  '当前用药有无安全问题',
  '今天适合做什么活动',
  '护理计划有什么注意事项',
]

async function sendMessage(text) {
  const question = text || inputText.value.trim()
  if (!question || isStreaming.value) return
  inputText.value = ''

  messages.value.push({ role: 'user', content: question })
  messages.value.push({ role: 'assistant', content: '' })
  isStreaming.value = true
  await scrollToBottom()

  const token = localStorage.getItem('token')
  const rid = auth.residentId

  try {
    const response = await fetch('/api/ai/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify({
        resident_id: rid,
        message: question,
        conversation_id: conversationId.value,
      }),
    })

    if (!response.ok) throw new Error('请求失败')

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n\n')
      buffer = lines.pop()

      for (const line of lines) {
        if (!line.startsWith('data:')) continue
        try {
          const data = JSON.parse(line.replace('data:', '').trim())
          if (data.type === 'start' && data.conversation_id) {
            conversationId.value = data.conversation_id
          } else if (data.type === 'chunk') {
            messages.value[messages.value.length - 1].content += data.content
            await scrollToBottom()
          }
        } catch {}
      }
    }
  } catch (e) {
    messages.value[messages.value.length - 1].content = '抱歉，AI 暂时无法回答，请稍后再试。'
    ElMessage.error('AI 连接异常')
  } finally {
    isStreaming.value = false
  }
}

async function scrollToBottom() {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}
</script>

<style scoped>
.ai-page { display: flex; flex-direction: column; height: calc(100vh - 140px); gap: 12px; }
.page-header { display: flex; align-items: center; gap: 12px; }
.page-header h2 { font-size: 18px; flex: 1; }

.quick-questions { background: #fff; border-radius: 12px; padding: 12px 16px; }
.quick-label { font-size: 13px; color: #909399; margin-bottom: 8px; }
.quick-btns { display: flex; gap: 8px; flex-wrap: wrap; }

.chat-container {
  flex: 1;
  background: #fff;
  border-radius: 16px;
  padding: 16px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 0;
}
.chat-empty { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px; color: #909399; }

.msg-row { display: flex; gap: 10px; align-items: flex-end; }
.msg-row.user { flex-direction: row-reverse; }

.avatar { width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; flex-shrink: 0; }
.ai-avatar   { background: #f0f7ff; }
.user-avatar { background: #f0fff4; }

.bubble {
  max-width: 75%;
  padding: 12px 16px;
  border-radius: 16px;
  font-size: 14px;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
}
.bubble.assistant { background: #f0f7ff; color: #303133; border-bottom-left-radius: 4px; }
.bubble.user      { background: linear-gradient(135deg, #43e97b, #38f9d7); color: #fff; border-bottom-right-radius: 4px; }
.cursor { animation: blink 0.8s infinite; }
@keyframes blink { 0%,100% { opacity: 1; } 50% { opacity: 0; } }

.input-area { display: flex; gap: 10px; background: #fff; border-radius: 16px; padding: 12px; }
.input-area .el-input { flex: 1; }
</style>
