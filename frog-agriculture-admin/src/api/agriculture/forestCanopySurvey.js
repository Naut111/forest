import request from '@/utils/request'

export function listForestCanopySurvey(query) {
  return request({ url: '/agriculture/forestCanopySurvey/list', method: 'get', params: query })
}

export function getForestCanopySurvey(surveyId) {
  return request({ url: '/agriculture/forestCanopySurvey/' + surveyId, method: 'get' })
}

export function addForestCanopySurvey(data) {
  return request({ url: '/agriculture/forestCanopySurvey', method: 'post', data: data })
}

export function updateForestCanopySurvey(data) {
  return request({ url: '/agriculture/forestCanopySurvey', method: 'put', data: data })
}

export function delForestCanopySurvey(surveyId) {
  return request({ url: '/agriculture/forestCanopySurvey/' + surveyId, method: 'delete' })
}