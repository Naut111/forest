import request from '@/utils/request'

// 查询凭证列表
export function listCredential(query) {
  return request({ url: '/credential/list', method: 'get', params: query })
}

// 查询凭证详细
export function getCredential(credentialId) {
  return request({ url: '/credential/' + credentialId, method: 'get' })
}

// 新增凭证
export function addCredential(data) {
  return request({ url: '/credential', method: 'post', data })
}

// 修改凭证
export function updateCredential(data) {
  return request({ url: '/credential', method: 'put', data })
}

// 删除凭证
export function delCredential(credentialIds) {
  return request({ url: '/credential/' + credentialIds, method: 'delete' })
}

// 根据实体查询凭证
export function getCredentialsByEntity(entityType, entityId) {
  return request({ url: '/credential/entity/' + entityType + '/' + entityId, method: 'get' })
}

// 验证凭证哈希链
export function verifyCredential(credentialId) {
  return request({ url: '/credential/verify/' + credentialId, method: 'get' })
}

// 查询凭证链路
export function getCredentialChain(projectId) {
  return request({ url: '/credential/chain/' + projectId, method: 'get' })
}
