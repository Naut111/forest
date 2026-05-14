import request from '@/utils/request'

export function listForestSurvivalCheck(query) {
  return request({ url: '/agriculture/forestSurvivalCheck/list', method: 'get', params: query })
}

export function getForestSurvivalCheck(checkId) {
  return request({ url: '/agriculture/forestSurvivalCheck/' + checkId, method: 'get' })
}

export function addForestSurvivalCheck(data) {
  return request({ url: '/agriculture/forestSurvivalCheck', method: 'post', data: data })
}

export function updateForestSurvivalCheck(data) {
  return request({ url: '/agriculture/forestSurvivalCheck', method: 'put', data: data })
}

export function delForestSurvivalCheck(checkId) {
  return request({ url: '/agriculture/forestSurvivalCheck/' + checkId, method: 'delete' })
}