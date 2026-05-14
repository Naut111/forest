import request from '@/utils/request'

// 查询导入记录列表
export function listImportRecord(query) {
  return request({
    url: '/agriculture/import/records',
    method: 'get',
    params: query
  })
}

// 查询导入记录详细
export function getImportRecord(id) {
  return request({
    url: '/agriculture/import/records/' + id,
    method: 'get'
  })
}

// 删除导入记录
export function delImportRecord(ids) {
  return request({
    url: '/agriculture/import/records/' + ids,
    method: 'delete'
  })
}
