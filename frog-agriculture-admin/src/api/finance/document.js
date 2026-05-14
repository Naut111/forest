import request from '@/utils/request'

export function listDocument(query) {
  return request({ url: '/finance/document/list', method: 'get', params: query })
}

export function getDocument(documentId) {
  return request({ url: '/finance/document/' + documentId, method: 'get' })
}

export function addDocument(data) {
  return request({ url: '/finance/document', method: 'post', data })
}

export function updateDocument(data) {
  return request({ url: '/finance/document', method: 'put', data })
}

export function delDocument(documentIds) {
  return request({ url: '/finance/document/' + documentIds, method: 'delete' })
}

export function getDocumentStatistics() {
  return request({ url: '/finance/document/statistics', method: 'get' })
}

export function linkCredential(documentId, credentialId) {
  return request({ url: '/finance/document/link-credential/' + documentId + '/' + credentialId, method: 'post' })
}
