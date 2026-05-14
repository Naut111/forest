import request from '@/utils/request'

// 查询地块附件列表
export function listAttachment(query) {
  return request({
    url: '/agriculture/attachment/list',
    method: 'get',
    params: query
  })
}

// 根据地块 ID 查询附件列表
export function listAttachmentsByLandId(landId) {
  return request({
    url: '/agriculture/attachment/listByLandId/' + landId,
    method: 'get'
  })
}

// 查询地块附件详细
export function getAttachment(attachmentId) {
  return request({
    url: '/agriculture/attachment/' + attachmentId,
    method: 'get'
  })
}

// 新增地块附件
export function addAttachment(data) {
  return request({
    url: '/agriculture/attachment',
    method: 'post',
    data: data
  })
}

// 修改地块附件
export function updateAttachment(data) {
  return request({
    url: '/agriculture/attachment',
    method: 'put',
    data: data
  })
}

// 删除地块附件
export function delAttachment(attachmentId) {
  return request({
    url: '/agriculture/attachment/' + attachmentId,
    method: 'delete'
  })
}
