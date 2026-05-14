import request from '@/utils/request'

// 发送消息
export function sendMessage(data) {
  return request({
    url: '/ai/chat',
    method: 'post',
    data: data
  })
}

// 获取会话列表
export function listSessions() {
  return request({
    url: '/ai/chat/sessions',
    method: 'get'
  })
}

// 获取会话消息
export function listMessages(sessionId) {
  return request({
    url: '/ai/chat/sessions/' + sessionId + '/messages',
    method: 'get'
  })
}

// 删除会话
export function deleteSession(sessionId) {
  return request({
    url: '/ai/chat/sessions/' + sessionId,
    method: 'delete'
  })
}

// 创建新会话
export function createSession(data) {
  return request({
    url: '/ai/chat/sessions',
    method: 'post',
    data: data
  })
}

// 流式发送消息 (SSE)
export function streamMessage(sessionId, content, { onMessage, onSession, onDone, onError }) {
  const token = sessionStorage.getItem('token') || ''
  const baseUrl = process.env.VUE_APP_BASE_API
  const params = new URLSearchParams({ content })
  if (sessionId) params.append('sessionId', sessionId)

  const url = `${baseUrl}/ai/chat/stream?${params.toString()}`

  return fetch(url, {
    headers: { 'Authorization': 'Bearer ' + token }
  }).then(response => {
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    function processChunk() {
      return reader.read().then(({ done, value }) => {
        if (done) return
        buffer += decoder.decode(value, { stream: true })

        const lines = buffer.split('\n')
        buffer = lines.pop() // keep incomplete line

        lines.forEach(line => {
          if (line.startsWith('event:')) {
            // store event name
            processChunk._eventName = line.substring(6).trim()
          } else if (line.startsWith('data:')) {
            const data = line.substring(5)
            const event = processChunk._eventName || 'message'
            processChunk._eventName = null

            if (event === 'message') {
              onMessage && onMessage(data)
            } else if (event === 'session') {
              try {
                const parsed = JSON.parse(data)
                onSession && onSession(parsed.sessionId)
              } catch (e) {}
            } else if (event === 'done') {
              try {
                const parsed = JSON.parse(data)
                onDone && onDone(parsed.sessionId)
              } catch (e) {
                onDone && onDone()
              }
            } else if (event === 'error') {
              onError && onError(data)
            }
          }
        })

        return processChunk()
      })
    }

    return processChunk()
  }).catch(err => {
    onError && onError(err.message || '连接失败')
  })
}
