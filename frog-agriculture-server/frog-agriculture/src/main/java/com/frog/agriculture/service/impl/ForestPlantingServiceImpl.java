package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestPlantingMapper;
import com.frog.agriculture.domain.ForestPlanting;
import com.frog.agriculture.service.IForestPlantingService;

@Service
public class ForestPlantingServiceImpl implements IForestPlantingService 
{
    @Autowired
    private ForestPlantingMapper forestPlantingMapper;

    @Override
    public ForestPlanting selectForestPlantingById(Long plantingId)
    {
        return forestPlantingMapper.selectForestPlantingById(plantingId);
    }

    @Override
    public ForestPlanting selectForestPlantingByLandId(Long landId)
    {
        return forestPlantingMapper.selectForestPlantingByLandId(landId);
    }

    @Override
    public List<ForestPlanting> selectForestPlantingList(ForestPlanting forestPlanting)
    {
        return forestPlantingMapper.selectForestPlantingList(forestPlanting);
    }

    @Override
    public int insertForestPlanting(ForestPlanting forestPlanting)
    {
        forestPlanting.setCreateTime(DateUtils.getNowDate());
        return forestPlantingMapper.insertForestPlanting(forestPlanting);
    }

    @Override
    public int updateForestPlanting(ForestPlanting forestPlanting)
    {
        forestPlanting.setUpdateTime(DateUtils.getNowDate());
        return forestPlantingMapper.updateForestPlanting(forestPlanting);
    }

    @Override
    public int deleteForestPlantingByIds(Long[] plantingIds)
    {
        return forestPlantingMapper.deleteForestPlantingByIds(plantingIds);
    }

    @Override
    public int deleteForestPlantingById(Long plantingId)
    {
        return forestPlantingMapper.deleteForestPlantingById(plantingId);
    }
}