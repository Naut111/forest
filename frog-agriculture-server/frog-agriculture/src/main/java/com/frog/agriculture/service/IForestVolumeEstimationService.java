package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestVolumeEstimation;

public interface IForestVolumeEstimationService 
{
    public ForestVolumeEstimation selectForestVolumeEstimationById(Long estimationId);
    public ForestVolumeEstimation selectForestVolumeEstimationByLandId(Long landId);
    public List<ForestVolumeEstimation> selectForestVolumeEstimationList(ForestVolumeEstimation forestVolumeEstimation);
    public int insertForestVolumeEstimation(ForestVolumeEstimation forestVolumeEstimation);
    public int updateForestVolumeEstimation(ForestVolumeEstimation forestVolumeEstimation);
    public int deleteForestVolumeEstimationByIds(Long[] estimationIds);
    public int deleteForestVolumeEstimationById(Long estimationId);
}