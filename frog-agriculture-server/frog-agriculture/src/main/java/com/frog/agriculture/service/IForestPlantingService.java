package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestPlanting;

public interface IForestPlantingService 
{
    public ForestPlanting selectForestPlantingById(Long plantingId);
    public ForestPlanting selectForestPlantingByLandId(Long landId);
    public List<ForestPlanting> selectForestPlantingList(ForestPlanting forestPlanting);
    public int insertForestPlanting(ForestPlanting forestPlanting);
    public int updateForestPlanting(ForestPlanting forestPlanting);
    public int deleteForestPlantingByIds(Long[] plantingIds);
    public int deleteForestPlantingById(Long plantingId);
}