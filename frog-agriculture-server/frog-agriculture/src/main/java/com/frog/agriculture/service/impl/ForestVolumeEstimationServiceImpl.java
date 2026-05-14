package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestVolumeEstimationMapper;
import com.frog.agriculture.domain.ForestVolumeEstimation;
import com.frog.agriculture.service.IForestVolumeEstimationService;

@Service
public class ForestVolumeEstimationServiceImpl implements IForestVolumeEstimationService 
{
    @Autowired
    private ForestVolumeEstimationMapper forestVolumeEstimationMapper;

    @Override
    public ForestVolumeEstimation selectForestVolumeEstimationById(Long estimationId)
    {
        return forestVolumeEstimationMapper.selectForestVolumeEstimationById(estimationId);
    }

    @Override
    public ForestVolumeEstimation selectForestVolumeEstimationByLandId(Long landId)
    {
        return forestVolumeEstimationMapper.selectForestVolumeEstimationByLandId(landId);
    }

    @Override
    public List<ForestVolumeEstimation> selectForestVolumeEstimationList(ForestVolumeEstimation forestVolumeEstimation)
    {
        return forestVolumeEstimationMapper.selectForestVolumeEstimationList(forestVolumeEstimation);
    }

    @Override
    public int insertForestVolumeEstimation(ForestVolumeEstimation forestVolumeEstimation)
    {
        forestVolumeEstimation.setCreateTime(DateUtils.getNowDate());
        return forestVolumeEstimationMapper.insertForestVolumeEstimation(forestVolumeEstimation);
    }

    @Override
    public int updateForestVolumeEstimation(ForestVolumeEstimation forestVolumeEstimation)
    {
        forestVolumeEstimation.setUpdateTime(DateUtils.getNowDate());
        return forestVolumeEstimationMapper.updateForestVolumeEstimation(forestVolumeEstimation);
    }

    @Override
    public int deleteForestVolumeEstimationByIds(Long[] estimationIds)
    {
        return forestVolumeEstimationMapper.deleteForestVolumeEstimationByIds(estimationIds);
    }

    @Override
    public int deleteForestVolumeEstimationById(Long estimationId)
    {
        return forestVolumeEstimationMapper.deleteForestVolumeEstimationById(estimationId);
    }
}