package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestWeedingBrush;

public interface IForestWeedingBrushService 
{
    public ForestWeedingBrush selectForestWeedingBrushById(Long weedingId);
    public ForestWeedingBrush selectForestWeedingBrushByLandId(Long landId);
    public List<ForestWeedingBrush> selectForestWeedingBrushList(ForestWeedingBrush forestWeedingBrush);
    public int insertForestWeedingBrush(ForestWeedingBrush forestWeedingBrush);
    public int updateForestWeedingBrush(ForestWeedingBrush forestWeedingBrush);
    public int deleteForestWeedingBrushByIds(Long[] weedingIds);
    public int deleteForestWeedingBrushById(Long weedingId);
}