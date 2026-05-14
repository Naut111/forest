package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestTimberScaling;

public interface IForestTimberScalingService 
{
    public ForestTimberScaling selectForestTimberScalingById(Long scalingId);
    public ForestTimberScaling selectForestTimberScalingByHarvestId(Long harvestId);
    public List<ForestTimberScaling> selectForestTimberScalingList(ForestTimberScaling forestTimberScaling);
    public int insertForestTimberScaling(ForestTimberScaling forestTimberScaling);
    public int updateForestTimberScaling(ForestTimberScaling forestTimberScaling);
    public int deleteForestTimberScalingByIds(Long[] scalingIds);
    public int deleteForestTimberScalingById(Long scalingId);
}