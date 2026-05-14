package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestPestControl;

public interface ForestPestControlMapper 
{
    public ForestPestControl selectForestPestControlById(Long controlId);
    public ForestPestControl selectForestPestControlByLandId(Long landId);
    public List<ForestPestControl> selectForestPestControlList(ForestPestControl forestPestControl);
    public int insertForestPestControl(ForestPestControl forestPestControl);
    public int updateForestPestControl(ForestPestControl forestPestControl);
    public int deleteForestPestControlById(Long controlId);
    public int deleteForestPestControlByIds(Long[] controlIds);
}