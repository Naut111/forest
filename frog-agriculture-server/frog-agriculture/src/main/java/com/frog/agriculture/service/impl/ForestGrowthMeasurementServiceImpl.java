package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestGrowthMeasurementMapper;
import com.frog.agriculture.domain.ForestGrowthMeasurement;
import com.frog.agriculture.service.IForestGrowthMeasurementService;

@Service
public class ForestGrowthMeasurementServiceImpl implements IForestGrowthMeasurementService 
{
    @Autowired
    private ForestGrowthMeasurementMapper forestGrowthMeasurementMapper;

    @Override
    public ForestGrowthMeasurement selectForestGrowthMeasurementById(Long measurementId)
    {
        return forestGrowthMeasurementMapper.selectForestGrowthMeasurementById(measurementId);
    }

    @Override
    public ForestGrowthMeasurement selectForestGrowthMeasurementByLandId(Long landId)
    {
        return forestGrowthMeasurementMapper.selectForestGrowthMeasurementByLandId(landId);
    }

    @Override
    public List<ForestGrowthMeasurement> selectForestGrowthMeasurementList(ForestGrowthMeasurement forestGrowthMeasurement)
    {
        return forestGrowthMeasurementMapper.selectForestGrowthMeasurementList(forestGrowthMeasurement);
    }

    @Override
    public int insertForestGrowthMeasurement(ForestGrowthMeasurement forestGrowthMeasurement)
    {
        forestGrowthMeasurement.setCreateTime(DateUtils.getNowDate());
        return forestGrowthMeasurementMapper.insertForestGrowthMeasurement(forestGrowthMeasurement);
    }

    @Override
    public int updateForestGrowthMeasurement(ForestGrowthMeasurement forestGrowthMeasurement)
    {
        forestGrowthMeasurement.setUpdateTime(DateUtils.getNowDate());
        return forestGrowthMeasurementMapper.updateForestGrowthMeasurement(forestGrowthMeasurement);
    }

    @Override
    public int deleteForestGrowthMeasurementByIds(Long[] measurementIds)
    {
        return forestGrowthMeasurementMapper.deleteForestGrowthMeasurementByIds(measurementIds);
    }

    @Override
    public int deleteForestGrowthMeasurementById(Long measurementId)
    {
        return forestGrowthMeasurementMapper.deleteForestGrowthMeasurementById(measurementId);
    }
}