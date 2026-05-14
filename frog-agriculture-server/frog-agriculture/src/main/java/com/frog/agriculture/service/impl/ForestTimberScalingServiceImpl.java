package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestTimberScalingMapper;
import com.frog.agriculture.domain.ForestTimberScaling;
import com.frog.agriculture.service.IForestTimberScalingService;

@Service
public class ForestTimberScalingServiceImpl implements IForestTimberScalingService 
{
    @Autowired
    private ForestTimberScalingMapper forestTimberScalingMapper;

    @Override
    public ForestTimberScaling selectForestTimberScalingById(Long scalingId)
    {
        return forestTimberScalingMapper.selectForestTimberScalingById(scalingId);
    }

    @Override
    public ForestTimberScaling selectForestTimberScalingByHarvestId(Long harvestId)
    {
        return forestTimberScalingMapper.selectForestTimberScalingByHarvestId(harvestId);
    }

    @Override
    public List<ForestTimberScaling> selectForestTimberScalingList(ForestTimberScaling forestTimberScaling)
    {
        return forestTimberScalingMapper.selectForestTimberScalingList(forestTimberScaling);
    }

    @Override
    public int insertForestTimberScaling(ForestTimberScaling forestTimberScaling)
    {
        forestTimberScaling.setCreateTime(DateUtils.getNowDate());
        return forestTimberScalingMapper.insertForestTimberScaling(forestTimberScaling);
    }

    @Override
    public int updateForestTimberScaling(ForestTimberScaling forestTimberScaling)
    {
        forestTimberScaling.setUpdateTime(DateUtils.getNowDate());
        return forestTimberScalingMapper.updateForestTimberScaling(forestTimberScaling);
    }

    @Override
    public int deleteForestTimberScalingByIds(Long[] scalingIds)
    {
        return forestTimberScalingMapper.deleteForestTimberScalingByIds(scalingIds);
    }

    @Override
    public int deleteForestTimberScalingById(Long scalingId)
    {
        return forestTimberScalingMapper.deleteForestTimberScalingById(scalingId);
    }
}