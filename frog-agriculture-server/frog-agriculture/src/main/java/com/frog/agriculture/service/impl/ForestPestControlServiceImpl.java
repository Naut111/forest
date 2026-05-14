package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestPestControlMapper;
import com.frog.agriculture.domain.ForestPestControl;
import com.frog.agriculture.service.IForestPestControlService;

@Service
public class ForestPestControlServiceImpl implements IForestPestControlService 
{
    @Autowired
    private ForestPestControlMapper forestPestControlMapper;

    @Override
    public ForestPestControl selectForestPestControlById(Long controlId)
    {
        return forestPestControlMapper.selectForestPestControlById(controlId);
    }

    @Override
    public ForestPestControl selectForestPestControlByLandId(Long landId)
    {
        return forestPestControlMapper.selectForestPestControlByLandId(landId);
    }

    @Override
    public List<ForestPestControl> selectForestPestControlList(ForestPestControl forestPestControl)
    {
        return forestPestControlMapper.selectForestPestControlList(forestPestControl);
    }

    @Override
    public int insertForestPestControl(ForestPestControl forestPestControl)
    {
        forestPestControl.setCreateTime(DateUtils.getNowDate());
        return forestPestControlMapper.insertForestPestControl(forestPestControl);
    }

    @Override
    public int updateForestPestControl(ForestPestControl forestPestControl)
    {
        forestPestControl.setUpdateTime(DateUtils.getNowDate());
        return forestPestControlMapper.updateForestPestControl(forestPestControl);
    }

    @Override
    public int deleteForestPestControlByIds(Long[] controlIds)
    {
        return forestPestControlMapper.deleteForestPestControlByIds(controlIds);
    }

    @Override
    public int deleteForestPestControlById(Long controlId)
    {
        return forestPestControlMapper.deleteForestPestControlById(controlId);
    }
}