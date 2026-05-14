import request from '@/utils/request'

// 检索农业知识库
export function searchAgriculture(data) {
  return request({
    url: '/api/kb/agriculture:search',
    method: 'post',
    data: data
  })
}

// 获取农业知识库信息
export function getAgricultureDatasets() {
  return request({
    url: '/api/kb/agriculture:datasets',
    method: 'get'
  })
}
