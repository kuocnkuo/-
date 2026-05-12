<template>
  <div class="ai-zone">
    <!-- 顶部 -->
    <div class="page-header">
      <el-button @click="$router.back()" :icon="ArrowLeft" circle />
      <h2>🤖 个人 AI 查询专区</h2>
    </div>

    <!-- 免责声明 -->
    <el-alert
      title="AI 回答仅供参考，不构成医疗诊断或处方建议。如有身体不适，请及时联系医护人员。"
      type="warning"
      :closable="false"
      show-icon
      style="margin-bottom:16px"
    />

    <!-- 快捷问题 -->
    <div class="quick-questions" v-if="messages.length === 0">
      <p class="quick-title">💡 你可以这样问：</p>
      <div class="quick-tags">
        <el-tag
          v-for="q in quickQuestions"
          :key="q"
          class="quick-tag"
          @click="sendMessage(q)"
          effect="plain"
          type="primary"
        >{{ q }}</el-tag>
      </div>
    </div>

    <!-- 对话区 -->
    <div class="chat-container" ref="chatContainer">
      <div v-for="(msg, idx) in messages" :key="idx" :class="['msg-row', msg.role]">
        <div v-if="msg.role === 'assistant'" class="avatar ai-avatar">🤖</div>
        <div class="bubble" :class="msg.role">
          <div class="bubble-content" v-html="formatContent(msg.content)" />
        </div>
        <div v-if="msg.role === 'user'" class="avatar user-avatar">👤</div>
      </div>

      <!-- 流式 loading -->
      <div v-if="streaming" class="msg-row assistant">
        <div class="avatar ai-avatar">🤖</div>
        <div class="bubble assistant">
          <div class="bubble-content">{{ streamingText }}<span class="cursor">▌</span></div>
        </div>
      </div>

      <div v-if="messages.length === 0 && !streaming" class="empty-chat">
        <div class="empty-icon">🤖</div>
        <p>您好！我是您的 AI 健康助手</p>
        <p class="empty-sub">我已了解老人的最新健康数据，可以为您解答相关问题</p>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="input-area">
      <el-input
        v-model="inputText"
        placeholder="输入您的问题，如：最近血压情况怎么样？"
        :disabled="streaming"
        @keydown.enter.exact.prevent="sendMessage()"
        size="large"
        class="chat-input"
        clearable
      />
      <el-button
        type="primary"
        size="large"
        :icon="Promotion"
        :disabled="!inputText.trim() || streaming"
        @click="sendMessage()"
        :loading="streaming"
      >发送</el-button>
    </div>

    <!-- 新对话按钮 -->
    <div class="new-chat-row" v-if="messages.length > 0">
      <el-button @click="newConversation" size="small" plain>+ 开启新对话</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ArrowLeft, Promotion } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const auth = useAuthStore()
const messages = ref([])
const inputText = ref('')
const streaming = ref(false)
const streamingText = ref('')
const chatContainer = ref(null)
const conversationId = ref(null)

const quickQuestions = [
  '分析最近的健康体征趋势',
  '当前用药有无安全注意事项',
  '今天适合做什么活动？',
  '护理方面有什么需要关注的？',
]

async function sendMessage(text) {
  const content = text || inputText.value.trim()
  if (!content || streaming.value) return

  inputText.value = ''
  messages.value.push({ role: 'user', content })
  await scrollToBottom()

  streaming.value = true
  streamingText.value = ''

  try {
    const response = await fetch('/api/ai/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${auth.token}`,
      },
      body: JSON.stringify({
        resident_id: auth.residentId,
        message: content,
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
      const lines = buffer.split('\n')
      buffer = lines.pop()

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        try {
          const data = JSON.parse(line.slice(6))
          if (data.type === 'start') {
            conversationId.value = data.conversation_id
          } else if (data.type === 'chunk') {
            streamingText.value += data.content
            await scrollToBottom()
          } else if (data.type === 'done') {
            messages.value.push({ role: 'assistant', content: streamingText.value })
            streamingText.value = ''
          }
        } catch {}
      }
    }
  } catch (e) {
    ElMessage.error('AI 服务暂时不可用，请稍后重试')
    streamingText.value = ''
  } finally {
    streaming.value = false
    await scrollToBottom()
  }
}

function newConversation() {
  messages.value = []
  conversationId.value = null
  streamingText.value = ''
}

function formatContent(text) {
  return (text || '')
    .replace(/\n/g, '<br>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
}

async function scrollToBottom() {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}
</script>

<style scoped>
.ai-zone { display: flex; flex-direction: column; gap: 12px; height: calc(100vh - 100px); }
.page-header { display: flex; align-items: center; gap: 12px; }
.page-header h2 { font-size: 18px; }

.quick-questions { background: #fff; border-radius: 12px; padding: 16px; }
.quick-title { color: #606266; font-size: 14px; margin-bottom: 10px; }
.quick-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.quick-tag { cursor: pointer; font-size: 13px; padding: 6px 14px; height: auto; border-radius: 20px; }
.quick-tag:hover { transform: translateY(-1px); }

.chat-container {
  flex: 1;
  background: #fff;
  border-radius: 16px;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 200px;
}

.empty-chat { text-align: center; margin: auto; color: #909399; }
.empty-icon { font-size: 56px; margin-bottom: 12px; }
.empty-sub { font-size: 13px; margin-top: 6px; }

.msg-row { display: flex; align-items: flex-end; gap: 10px; }
.msg-row.user { flex-direction: row-reverse; }

.avatar { width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0; }
.ai-avatar { background: #ecf5ff; }
.user-avatar { background: #f0f9eb; }

.bubble { max-width: 72%; border-radius: 16px; padding: 12px 16px; font-size: 14px; line-height: 1.7; }
.bubble.assistant { background: #f0f7ff; color: #303133; border-bottom-left-radius: 4px; }
.bubble.user { background: linear-gradient(135deg, #43e97b, #38f9d7); color: #fff; border-bottom-right-radius: 4px; }

.cursor { animation: blink 0.8s infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }

.input-area { display: flex; gap: 10px; background: #fff; border-radius: 12px; padding: 12px; }
.chat-input { flex: 1; }
.new-chat-row { text-align: center; }
</style>
