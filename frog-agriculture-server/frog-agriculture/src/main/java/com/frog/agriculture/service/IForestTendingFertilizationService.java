package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestTendingFertilization;

public interface IForestTendingFertilizationService 
{
    public ForestTendingFertilization selectForestTendingFertilizationById(Long tendingId);
    public ForestTendingFertilization selectForestTendingFertilizationByLandId(Long landId);
    public List<ForestTendingFertilization> selectForestTendingFertilizationList(ForestTendingFertilization forestTendingFertilization);
    public int insertForestTendingFertilization(ForestTendingFertilization forestTendingFertilization);
    public int updateForestTendingFertilization(ForestTendingFertilization forestTendingFertilization);
    public int deleteForestTendingFertilizationByIds(Long[] tendingIds);
    public int deleteForestTendingFertilizationById(Long tendingId);
}