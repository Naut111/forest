package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestWeedingBrushMapper;
import com.frog.agriculture.domain.ForestWeedingBrush;
import com.frog.agriculture.service.IForestWeedingBrushService;

@Service
public class ForestWeedingBrushServiceImpl implements IForestWeedingBrushService 
{
    @Autowired
    private ForestWeedingBrushMapper forestWeedingBrushMapper;

    @Override
    public ForestWeedingBrush selectForestWeedingBrushById(Long weedingId)
    {
        return forestWeedingBrushMapper.selectForestWeedingBrushById(weedingId);
    }

    @Override
    public ForestWeedingBrush selectForestWeedingBrushByLandId(Long landId)
    {
        return forestWeedingBrushMapper.selectForestWeedingBrushByLandId(landId);
    }

    @Override
    public List<ForestWeedingBrush> selectForestWeedingBrushList(ForestWeedingBrush forestWeedingBrush)
    {
        return forestWeedingBrushMapper.selectForestWeedingBrushList(forestWeedingBrush);
    }

    @Override
    public int insertForestWeedingBrush(ForestWeedingBrush forestWeedingBrush)
    {
        forestWeedingBrush.setCreateTime(DateUtils.getNowDate());
        return forestWeedingBrushMapper.insertForestWeedingBrush(forestWeedingBrush);
    }

    @Override
    public int updateForestWeedingBrush(ForestWeedingBrush forestWeedingBrush)
    {
        forestWeedingBrush.setUpdateTime(DateUtils.getNowDate());
        return forestWeedingBrushMapper.updateForestWeedingBrush(forestWeedingBrush);
    }

    @Override
    public int deleteForestWeedingBrushByIds(Long[] weedingIds)
    {
        return forestWeedingBrushMapper.deleteForestWeedingBrushByIds(weedingIds);
    }

    @Override
    public int deleteForestWeedingBrushById(Long weedingId)
    {
        return forestWeedingBrushMapper.deleteForestWeedingBrushById(weedingId);
    }
}