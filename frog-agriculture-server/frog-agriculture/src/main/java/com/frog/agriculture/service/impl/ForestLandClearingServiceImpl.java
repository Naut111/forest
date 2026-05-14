package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestLandClearingMapper;
import com.frog.agriculture.domain.ForestLandClearing;
import com.frog.agriculture.service.IForestLandClearingService;

@Service
public class ForestLandClearingServiceImpl implements IForestLandClearingService 
{
    @Autowired
    private ForestLandClearingMapper forestLandClearingMapper;

    @Override
    public ForestLandClearing selectForestLandClearingById(Long clearingId)
    {
        return forestLandClearingMapper.selectForestLandClearingById(clearingId);
    }

    @Override
    public ForestLandClearing selectForestLandClearingByLandId(Long landId)
    {
        return forestLandClearingMapper.selectForestLandClearingByLandId(landId);
    }

    @Override
    public List<ForestLandClearing> selectForestLandClearingList(ForestLandClearing forestLandClearing)
    {
        return forestLandClearingMapper.selectForestLandClearingList(forestLandClearing);
    }

    @Override
    public int insertForestLandClearing(ForestLandClearing forestLandClearing)
    {
        forestLandClearing.setCreateTime(DateUtils.getNowDate());
        return forestLandClearingMapper.insertForestLandClearing(forestLandClearing);
    }

    @Override
    public int updateForestLandClearing(ForestLandClearing forestLandClearing)
    {
        forestLandClearing.setUpdateTime(DateUtils.getNowDate());
        return forestLandClearingMapper.updateForestLandClearing(forestLandClearing);
    }

    @Override
    public int deleteForestLandClearingByIds(Long[] clearingIds)
    {
        return forestLandClearingMapper.deleteForestLandClearingByIds(clearingIds);
    }

    @Override
    public int deleteForestLandClearingById(Long clearingId)
    {
        return forestLandClearingMapper.deleteForestLandClearingById(clearingId);
    }
}