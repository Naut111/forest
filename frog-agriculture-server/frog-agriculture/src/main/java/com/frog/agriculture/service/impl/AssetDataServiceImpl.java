package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.agriculture.domain.AssetData;
import com.frog.agriculture.mapper.AssetDataMapper;
import com.frog.agriculture.service.IAssetDataService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.common.utils.DateUtils;

/**
 * 资产数据 Service 业务层处理
 */
@Service
public class AssetDataServiceImpl implements IAssetDataService 
{
    @Autowired
    private AssetDataMapper assetDataMapper;

    /**
     * 查询资产数据
     */
    @Override
    public AssetData selectAssetDataById(Long assetId)
    {
        return assetDataMapper.selectAssetDataById(assetId);
    }

    /**
     * 查询资产数据列表
     */
    @Override
    public List<AssetData> selectAssetDataList(AssetData assetData)
    {
        return assetDataMapper.selectAssetDataList(assetData);
    }

    /**
     * 新增资产数据
     */
    @Override
    public int insertAssetData(AssetData assetData)
    {
        assetData.setCreateTime(DateUtils.getNowDate());
        return assetDataMapper.insertAssetData(assetData);
    }

    /**
     * 修改资产数据
     */
    @Override
    public int updateAssetData(AssetData assetData)
    {
        assetData.setUpdateTime(DateUtils.getNowDate());
        return assetDataMapper.updateAssetData(assetData);
    }

    /**
     * 批量删除资产数据
     */
    @Override
    public int deleteAssetDataByIds(Long[] assetIds)
    {
        return assetDataMapper.deleteAssetDataByIds(assetIds);
    }

    /**
     * 删除资产数据信息
     */
    @Override
    public int deleteAssetDataById(Long assetId)
    {
        return assetDataMapper.deleteAssetDataById(assetId);
    }
}
