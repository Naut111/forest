import request from '@/utils/request'

// 查询资产项目列表
export function listAssetProject(query) {
  return request({
    url: '/agriculture/assetProject/list',
    method: 'get',
    params: query
  })
}

// 获取资产项目详细信息
export function getAssetProject(projectId) {
  return request({
    url: '/agriculture/assetProject/' + projectId,
    method: 'get'
  })
}

// 新增资产项目
export function addAssetProject(data) {
  return request({
    url: '/agriculture/assetProject',
    method: 'post',
    data: data
  })
}

// 修改资产项目
export function updateAssetProject(data) {
  return request({
    url: '/agriculture/assetProject',
    method: 'put',
    data: data
  })
}

// 删除资产项目
export function delAssetProject(projectId) {
  return request({
    url: '/agriculture/assetProject/' + projectId,
    method: 'delete'
  })
}
