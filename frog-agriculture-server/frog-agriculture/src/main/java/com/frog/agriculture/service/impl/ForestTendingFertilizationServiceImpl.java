package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestTendingFertilizationMapper;
import com.frog.agriculture.domain.ForestTendingFertilization;
import com.frog.agriculture.service.IForestTendingFertilizationService;

@Service
public class ForestTendingFertilizationServiceImpl implements IForestTendingFertilizationService 
{
    @Autowired
    private ForestTendingFertilizationMapper forestTendingFertilizationMapper;

    @Override
    public ForestTendingFertilization selectForestTendingFertilizationById(Long tendingId)
    {
        return forestTendingFertilizationMapper.selectForestTendingFertilizationById(tendingId);
    }

    @Override
    public ForestTendingFertilization selectForestTendingFertilizationByLandId(Long landId)
    {
        return forestTendingFertilizationMapper.selectForestTendingFertilizationByLandId(landId);
    }

    @Override
    public List<ForestTendingFertilization> selectForestTendingFertilizationList(ForestTendingFertilization forestTendingFertilization)
    {
        return forestTendingFertilizationMapper.selectForestTendingFertilizationList(forestTendingFertilization);
    }

    @Override
    public int insertForestTendingFertilization(ForestTendingFertilization forestTendingFertilization)
    {
        forestTendingFertilization.setCreateTime(DateUtils.getNowDate());
        return forestTendingFertilizationMapper.insertForestTendingFertilization(forestTendingFertilization);
    }

    @Override
    public int updateForestTendingFertilization(ForestTendingFertilization forestTendingFertilization)
    {
        forestTendingFertilization.setUpdateTime(DateUtils.getNowDate());
        return forestTendingFertilizationMapper.updateForestTendingFertilization(forestTendingFertilization);
    }

    @Override
    public int deleteForestTendingFertilizationByIds(Long[] tendingIds)
    {
        return forestTendingFertilizationMapper.deleteForestTendingFertilizationByIds(tendingIds);
    }

    @Override
    public int deleteForestTendingFertilizationById(Long tendingId)
    {
        return forestTendingFertilizationMapper.deleteForestTendingFertilizationById(tendingId);
    }
}