package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestVolumeEstimation;

public interface ForestVolumeEstimationMapper 
{
    public ForestVolumeEstimation selectForestVolumeEstimationById(Long estimationId);
    public ForestVolumeEstimation selectForestVolumeEstimationByLandId(Long landId);
    public List<ForestVolumeEstimation> selectForestVolumeEstimationList(ForestVolumeEstimation forestVolumeEstimation);
    public int insertForestVolumeEstimation(ForestVolumeEstimation forestVolumeEstimation);
    public int updateForestVolumeEstimation(ForestVolumeEstimation forestVolumeEstimation);
    public int deleteForestVolumeEstimationById(Long estimationId);
    public int deleteForestVolumeEstimationByIds(Long[] estimationIds);
}