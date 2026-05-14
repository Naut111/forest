package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestGrowthMeasurement;

public interface IForestGrowthMeasurementService 
{
    public ForestGrowthMeasurement selectForestGrowthMeasurementById(Long measurementId);
    public ForestGrowthMeasurement selectForestGrowthMeasurementByLandId(Long landId);
    public List<ForestGrowthMeasurement> selectForestGrowthMeasurementList(ForestGrowthMeasurement forestGrowthMeasurement);
    public int insertForestGrowthMeasurement(ForestGrowthMeasurement forestGrowthMeasurement);
    public int updateForestGrowthMeasurement(ForestGrowthMeasurement forestGrowthMeasurement);
    public int deleteForestGrowthMeasurementByIds(Long[] measurementIds);
    public int deleteForestGrowthMeasurementById(Long measurementId);
}