<template>
  <div class="ai-assistant">
    <!-- 浮动按钮 -->
    <div class="ai-fab" @click="togglePanel" :class="{ active: showPanel }">
      <i class="el-icon-chat-dot-round"></i>
    </div>

    <!-- 对话面板 -->
    <transition name="ai-slide">
      <div v-if="showPanel" class="ai-panel">
        <div class="ai-panel-header">
          <span class="ai-panel-title">AI 智能助手</span>
          <div class="ai-panel-actions">
            <el-tooltip content="新对话" placement="top">
              <i class="el-icon-plus" @click="newSession"></i>
            </el-tooltip>
            <el-tooltip content="历史记录" placement="top">
              <i class="el-icon-time" @click="showHistory = !showHistory"></i>
            </el-tooltip>
            <i class="el-icon-close" @click="showPanel = false"></i>
          </div>
        </div>

        <!-- 历史会话列表 -->
        <div v-if="showHistory" class="ai-history">
          <div class="ai-history-title">历史对话</div>
          <div v-if="sessions.length === 0" class="ai-history-empty">暂无历史对话</div>
          <div
            v-for="session in sessions"
            :key="session.sessionId"
            class="ai-history-item"
            :class="{ active: currentSessionId === session.sessionId }"
            @click="loadSession(session)"
          >
            <span class="ai-history-item-title">{{ session.title }}</span>
            <i class="el-icon-delete" @click.stop="removeSession(session.sessionId)"></i>
          </div>
        </div>

        <!-- 消息区域 -->
        <div v-else class="ai-messages" ref="messagesContainer">
          <div v-if="messages.length === 0" class="ai-welcome">
            <div class="ai-welcome-icon"><i class="el-icon-magic-stick"></i></div>
            <div class="ai-welcome-title">你好，我是AI助手</div>
            <div class="ai-welcome-desc">我可以帮你查询农业数据、设备状态、种植信息等</div>
            <div class="ai-welcome-tips">
              <div class="ai-tip" @click="sendQuickMessage('当前有哪些设备在线？')">当前有哪些设备在线？</div>
              <div class="ai-tip" @click="sendQuickMessage('今天有什么告警记录？')">今天有什么告警记录？</div>
              <div class="ai-tip" @click="sendQuickMessage('各地块种植情况如何？')">各地块种植情况如何？</div>
            </div>
          </div>
          <div v-for="(msg, index) in messages" :key="index" class="ai-message" :class="msg.role">
            <div class="ai-message-avatar">
              <i :class="msg.role === 'user' ? 'el-icon-user' : 'el-icon-magic-stick'"></i>
            </div>
            <div class="ai-message-content">
              <div class="ai-message-text" v-html="renderMarkdown(msg.content)"></div>
            </div>
          </div>
          <div v-if="loading" class="ai-message assistant">
            <div class="ai-message-avatar"><i class="el-icon-magic-stick"></i></div>
            <div class="ai-message-content">
              <div class="ai-message-text ai-typing">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        </div>

        <!-- 输入区域 -->
        <div class="ai-input-area">
          <el-input
            v-model="inputText"
            type="textarea"
            :rows="1"
            :autosize="{ minRows: 1, maxRows: 4 }"
            placeholder="输入你的问题..."
            @keydown.enter.native="handleEnter"
            :disabled="loading"
          ></el-input>
          <el-button
            class="ai-send-btn"
            type="primary"
            icon="el-icon-s-promotion"
            circle
            size="small"
            :loading="loading"
            :disabled="!inputText.trim()"
            @click="handleSend"
          ></el-button>
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { sendMessage, streamMessage, listSessions, listMessages, deleteSession } from '@/api/ai/chat'
import { getToken } from '@/utils/auth'

export default {
  name: 'AiAssistant',
  data() {
    return {
      showPanel: false,
      showHistory: false,
      inputText: '',
      messages: [],
      sessions: [],
      currentSessionId: null,
      loading: false
    }
  },
  methods: {
    togglePanel() {
      this.showPanel = !this.showPanel
      if (this.showPanel && this.sessions.length === 0) {
        this.loadSessions()
      }
    },
    loadSessions() {
      listSessions().then(res => {
        this.sessions = res.data || []
      })
    },
    loadSession(session) {
      this.currentSessionId = session.sessionId
      this.showHistory = false
      listMessages(session.sessionId).then(res => {
        this.messages = res.data || []
        this.$nextTick(() => this.scrollToBottom())
      })
    },
    newSession() {
      this.currentSessionId = null
      this.messages = []
      this.showHistory = false
    },
    removeSession(sessionId) {
      this.$confirm('确定删除该对话？', '提示', { type: 'warning' }).then(() => {
        deleteSession(sessionId).then(() => {
          this.sessions = this.sessions.filter(s => s.sessionId !== sessionId)
          if (this.currentSessionId === sessionId) {
            this.currentSessionId = null
            this.messages = []
          }
          this.$message.success('已删除')
        })
      }).catch(() => {})
    },
    sendQuickMessage(text) {
      this.inputText = text
      this.handleSend()
    },
    handleEnter(e) {
      if (e.shiftKey) return // Shift+Enter 换行
      e.preventDefault()
      this.handleSend()
    },
    handleSend() {
      const content = this.inputText.trim()
      if (!content || this.loading) return

      // 先显示用户消息
      this.messages.push({ role: 'user', content })
      this.inputText = ''
      this.loading = true
      this.$nextTick(() => this.scrollToBottom())

      // 先用非流式接口 (带工具调用支持)，回退到流式
      sendMessage({
        sessionId: this.currentSessionId,
        content: content
      }).then(res => {
        const data = res.data
        if (data.sessionId && !this.currentSessionId) {
          this.currentSessionId = data.sessionId
          this.loadSessions()
        }
        // 打字机效果
        this.typewriterEffect(data.message.content)
      }).catch(err => {
        this.messages.push({
          role: 'assistant',
          content: '抱歉，请求出错了：' + (err.msg || '请稍后重试')
        })
        this.loading = false
      })
    },
    typewriterEffect(fullText) {
      // 添加空的助手消息
      const msgIndex = this.messages.length
      this.messages.push({ role: 'assistant', content: '' })
      this.loading = false

      let i = 0
      const speed = 20 // ms per character
      const timer = setInterval(() => {
        if (i < fullText.length) {
          // 每次追加一到几个字符
          const chunk = fullText.substring(i, Math.min(i + 3, fullText.length))
          this.$set(this.messages, msgIndex, {
            role: 'assistant',
            content: this.messages[msgIndex].content + chunk
          })
          i += chunk.length
          this.scrollToBottom()
        } else {
          clearInterval(timer)
        }
      }, speed)
    },
    scrollToBottom() {
      const container = this.$refs.messagesContainer
      if (container) {
        container.scrollTop = container.scrollHeight
      }
    },
    renderMarkdown(text) {
      if (!text) return ''
      // 简单的 Markdown 渲染
      return text
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br>')
    }
  }
}
</script>

<style lang="scss" scoped>
.ai-assistant {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 9999;
}

.ai-fab {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: linear-gradient(135deg, #67C23A, #409EFF);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.4);
  transition: all 0.3s;
  font-size: 24px;

  &:hover {
    transform: scale(1.1);
    box-shadow: 0 6px 20px rgba(64, 158, 255, 0.5);
  }

  &.active {
    background: linear-gradient(135deg, #409EFF, #67C23A);
  }
}

.ai-panel {
  position: absolute;
  bottom: 66px;
  right: 0;
  width: 400px;
  height: 560px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.ai-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  background: linear-gradient(135deg, #67C23A, #409EFF);
  color: #fff;
}

.ai-panel-title {
  font-size: 15px;
  font-weight: 600;
}

.ai-panel-actions {
  display: flex;
  gap: 12px;

  i {
    cursor: pointer;
    font-size: 16px;
    opacity: 0.85;
    &:hover { opacity: 1; }
  }
}

.ai-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.ai-welcome {
  text-align: center;
  padding: 40px 20px 20px;

  .ai-welcome-icon {
    font-size: 40px;
    color: #409EFF;
    margin-bottom: 12px;
  }

  .ai-welcome-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 8px;
  }

  .ai-welcome-desc {
    font-size: 13px;
    color: #909399;
    margin-bottom: 20px;
  }

  .ai-welcome-tips {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .ai-tip {
    padding: 10px 16px;
    background: #f5f7fa;
    border-radius: 8px;
    font-size: 13px;
    color: #606266;
    cursor: pointer;
    transition: all 0.2s;
    &:hover {
      background: #ecf5ff;
      color: #409EFF;
    }
  }
}

.ai-message {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;

  &.user {
    flex-direction: row-reverse;

    .ai-message-content {
      background: #409EFF;
      color: #fff;
      border-radius: 12px 2px 12px 12px;
    }

    .ai-message-avatar {
      background: #409EFF;
    }
  }

  &.assistant {
    .ai-message-content {
      background: #f5f7fa;
      color: #303133;
      border-radius: 2px 12px 12px 12px;
    }

    .ai-message-avatar {
      background: #67C23A;
    }
  }
}

.ai-message-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
  font-size: 16px;
}

.ai-message-content {
  max-width: 280px;
  padding: 10px 14px;
  font-size: 13px;
  line-height: 1.6;
  word-break: break-word;
}

.ai-typing {
  display: flex;
  gap: 4px;
  padding: 4px 0;

  span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #909399;
    animation: typing 1.4s infinite;

    &:nth-child(2) { animation-delay: 0.2s; }
    &:nth-child(3) { animation-delay: 0.4s; }
  }
}

@keyframes typing {
  0%, 60%, 100% { opacity: 0.3; transform: scale(0.8); }
  30% { opacity: 1; transform: scale(1); }
}

.ai-input-area {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid #EBEEF5;
}

.ai-send-btn {
  flex-shrink: 0;
  margin-bottom: 1px;
}

.ai-history {
  flex: 1;
  overflow-y: auto;
  padding: 12px 16px;

  .ai-history-title {
    font-size: 13px;
    color: #909399;
    margin-bottom: 12px;
  }

  .ai-history-empty {
    text-align: center;
    color: #C0C4CC;
    padding: 40px 0;
    font-size: 13px;
  }

  .ai-history-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 12px;
    border-radius: 8px;
    cursor: pointer;
    margin-bottom: 4px;
    transition: background 0.2s;

    &:hover {
      background: #f5f7fa;
    }

    &.active {
      background: #ecf5ff;
    }

    .ai-history-item-title {
      flex: 1;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-size: 13px;
      color: #606266;
    }

    .el-icon-delete {
      color: #C0C4CC;
      opacity: 0;
      transition: opacity 0.2s;
      &:hover { color: #F56C6C; }
    }

    &:hover .el-icon-delete {
      opacity: 1;
    }
  }
}

// 动画
.ai-slide-enter-active, .ai-slide-leave-active {
  transition: all 0.3s ease;
}
.ai-slide-enter, .ai-slide-leave-to {
  opacity: 0;
  transform: translateY(20px) scale(0.95);
}
</style>
