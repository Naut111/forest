package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestWeedingBrush;

public interface ForestWeedingBrushMapper 
{
    public ForestWeedingBrush selectForestWeedingBrushById(Long weedingId);
    public ForestWeedingBrush selectForestWeedingBrushByLandId(Long landId);
    public List<ForestWeedingBrush> selectForestWeedingBrushList(ForestWeedingBrush forestWeedingBrush);
    public int insertForestWeedingBrush(ForestWeedingBrush forestWeedingBrush);
    public int updateForestWeedingBrush(ForestWeedingBrush forestWeedingBrush);
    public int deleteForestWeedingBrushById(Long weedingId);
    public int deleteForestWeedingBrushByIds(Long[] weedingIds);
}