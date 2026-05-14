package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestTimberScaling;

public interface ForestTimberScalingMapper 
{
    public ForestTimberScaling selectForestTimberScalingById(Long scalingId);
    public ForestTimberScaling selectForestTimberScalingByHarvestId(Long harvestId);
    public List<ForestTimberScaling> selectForestTimberScalingList(ForestTimberScaling forestTimberScaling);
    public int insertForestTimberScaling(ForestTimberScaling forestTimberScaling);
    public int updateForestTimberScaling(ForestTimberScaling forestTimberScaling);
    public int deleteForestTimberScalingById(Long scalingId);
    public int deleteForestTimberScalingByIds(Long[] scalingIds);
}