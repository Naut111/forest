package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.agriculture.domain.AssetProject;
import com.frog.agriculture.mapper.AssetProjectMapper;
import com.frog.agriculture.service.IAssetProjectService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.common.utils.DateUtils;

/**
 * 资产项目 Service 业务层处理
 */
@Service
public class AssetProjectServiceImpl implements IAssetProjectService 
{
    @Autowired
    private AssetProjectMapper assetProjectMapper;

    /**
     * 查询资产项目
     */
    @Override
    public AssetProject selectAssetProjectById(Long projectId)
    {
        return assetProjectMapper.selectAssetProjectById(projectId);
    }

    /**
     * 查询资产项目列表
     */
    @Override
    public List<AssetProject> selectAssetProjectList(AssetProject assetProject)
    {
        return assetProjectMapper.selectAssetProjectList(assetProject);
    }

    /**
     * 新增资产项目
     */
    @Override
    public int insertAssetProject(AssetProject assetProject)
    {
        assetProject.setCreateTime(DateUtils.getNowDate());
        return assetProjectMapper.insertAssetProject(assetProject);
    }

    /**
     * 修改资产项目
     */
    @Override
    public int updateAssetProject(AssetProject assetProject)
    {
        assetProject.setUpdateTime(DateUtils.getNowDate());
        return assetProjectMapper.updateAssetProject(assetProject);
    }

    /**
     * 批量删除资产项目
     */
    @Override
    public int deleteAssetProjectByIds(Long[] projectIds)
    {
        return assetProjectMapper.deleteAssetProjectByIds(projectIds);
    }

    /**
     * 删除资产项目信息
     */
    @Override
    public int deleteAssetProjectById(Long projectId)
    {
        return assetProjectMapper.deleteAssetProjectById(projectId);
    }
}
